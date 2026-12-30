"""Energy cost floors (LCOE), 24/7 BESS firming, and planetary waste-heat ceilings.

Incorporates:
- Explicit BESS + PV overbuild + transmission firming for 24/7 Solar+BESS.
- Thermal-to-electric conversion efficiency (eta_th) separating TW_th from TW_e.
- Desert Solar PV albedo warming delta_Q / P_e = (alpha_surface - alpha_pv) / eta_pv.

See docs/decisions-and-assumptions.md entries A-001, A-002, A-003, A-013.
"""

from __future__ import annotations

from dataclasses import dataclass

HOURS_PER_YEAR = 8760.0
EARTH_SURFACE_AREA_M2 = 5.10072e14  # m^2
EARTH_INTERCEPTED_SOLAR_TW = 173_000.0  # TW total solar flux intercepted by Earth
CURRENT_GLOBAL_PRIMARY_POWER_TW = 19.5  # TW (~171,000 TWh/yr primary thermal equivalent)
DEFAULT_CLIMATE_SENSITIVITY_K_PER_WM2 = 0.81  # ~3.0 K per 3.7 W/m^2 forcing


@dataclass(frozen=True)
class EnergySourceSpec:
    """Bottom-up engineering parameters for an electricity generation regime."""

    name: str
    capex_usd_per_kw: float  # Installed nameplate capital cost incl. IDC ($/kW_e)
    wacc: float  # Real weighted average cost of capital (e.g., 0.05)
    lifetime_years: float  # Economic/technical plant lifetime (years)
    capacity_factor: float  # Fraction of 8760 hrs/yr operated at nameplate (0..1]
    fixed_om_usd_per_kw_yr: float  # Fixed O&M ($/kW-yr)
    variable_om_usd_per_kwh: float  # Variable O&M incl. periodic replacement ($/kWh)
    fuel_usd_per_kwh: float  # Fuel cost ($/kWh)
    firming_and_grid_usd_per_kwh: float  # Storage firming, overbuild, transmission, cooling ($/kWh)
    land_m2_per_kw_nameplate: float  # Direct land footprint per nameplate kW_e (m^2/kW)
    thermal_efficiency: float = 0.38  # Electric / thermal output for thermal plants (used for waste heat)
    net_waste_heat_per_electric_w: float | None = None  # Override W_th added to Earth per W_e delivered


def capital_recovery_factor(wacc: float, lifetime_years: float) -> float:
    """Compute annual capital recovery factor CRF(r, N)."""
    if lifetime_years <= 0:
        raise ValueError("lifetime_years must be positive")
    if wacc < 0:
        raise ValueError("wacc must be non-negative")
    if wacc == 0:
        return 1.0 / lifetime_years
    factor = (1.0 + wacc) ** lifetime_years
    return (wacc * factor) / (factor - 1.0)


def solar_albedo_waste_heat_ratio(
    surface_albedo: float = 0.35,
    pv_albedo: float = 0.10,
    pv_efficiency: float = 0.25,
) -> float:
    """Net additional planetary thermal power per delivered electric watt (W_th / W_e) for solar PV.

    Because generated electricity P_e = eta_PV * I ultimately degrades to heat on Earth, the
    net increase in absorbed solar radiation relative to the undisturbed surface is
    delta_Q = (alpha_surface - alpha_PV) * I = ((alpha_surface - alpha_PV) / eta_PV) * P_e.
    """
    if not (0.0 < pv_efficiency <= 1.0):
        raise ValueError("pv_efficiency must be in (0, 1]")
    if not (0.0 <= surface_albedo <= 1.0 and 0.0 <= pv_albedo <= 1.0):
        raise ValueError("albedos must be in [0, 1]")
    return max(0.0, (surface_albedo - pv_albedo) / pv_efficiency)


def compute_solar_bess_firming_usd_per_kwh(
    storage_hours_per_avg_kw: float = 14.0,
    bess_capex_usd_per_kwh: float = 65.0,
    bess_lifetime_years: float = 15.0,
    bess_roundtrip_efficiency: float = 0.85,
    bess_om_fraction: float = 0.02,
    wacc: float = 0.05,
    pv_overbuild_factor: float = 1.45,
    raw_pv_lcoe_usd_per_kwh: float = 0.012,
    transmission_usd_per_kwh: float = 0.008,
) -> dict[str, float]:
    """Bottom-up 24/7 firming cost for Solar+BESS: battery CapEx/O&M + PV overbuild + transmission."""
    if not (0.0 < bess_roundtrip_efficiency <= 1.0):
        raise ValueError("bess_roundtrip_efficiency must be in (0, 1]")
    if pv_overbuild_factor < 1.0:
        raise ValueError("pv_overbuild_factor must be >= 1.0")

    gross_storage_kwh_per_avg_kw = storage_hours_per_avg_kw / bess_roundtrip_efficiency
    bess_crf = capital_recovery_factor(wacc, bess_lifetime_years)
    annual_bess_usd_per_avg_kw = gross_storage_kwh_per_avg_kw * bess_capex_usd_per_kwh * (
        bess_crf + bess_om_fraction
    )
    bess_usd_per_kwh = annual_bess_usd_per_avg_kw / HOURS_PER_YEAR
    overbuild_usd_per_kwh = (pv_overbuild_factor - 1.0) * raw_pv_lcoe_usd_per_kwh
    total_firming = bess_usd_per_kwh + overbuild_usd_per_kwh + transmission_usd_per_kwh
    return {
        "bess_usd_per_kwh": bess_usd_per_kwh,
        "overbuild_usd_per_kwh": overbuild_usd_per_kwh,
        "transmission_usd_per_kwh": transmission_usd_per_kwh,
        "total_firming_usd_per_kwh": total_firming,
    }


def compute_lcoe(spec: EnergySourceSpec) -> dict[str, float | str]:
    """Return itemized LCOE ($/kWh and $/MWh), land power density (W_e/m^2), and waste-heat factor."""
    if not (0.0 < spec.capacity_factor <= 1.0):
        raise ValueError("capacity_factor must be in (0, 1]")
    if spec.land_m2_per_kw_nameplate <= 0:
        raise ValueError("land_m2_per_kw_nameplate must be positive")
    if not (0.0 < spec.thermal_efficiency <= 1.0):
        raise ValueError("thermal_efficiency must be in (0, 1]")

    crf = capital_recovery_factor(spec.wacc, spec.lifetime_years)
    annual_kwh_per_kw = spec.capacity_factor * HOURS_PER_YEAR

    capex_comp = (spec.capex_usd_per_kw * crf) / annual_kwh_per_kw
    fixed_om_comp = spec.fixed_om_usd_per_kw_yr / annual_kwh_per_kw
    variable_om_comp = spec.variable_om_usd_per_kwh
    fuel_comp = spec.fuel_usd_per_kwh
    firming_grid_comp = spec.firming_and_grid_usd_per_kwh

    total_kwh = (
        capex_comp + fixed_om_comp + variable_om_comp + fuel_comp + firming_grid_comp
    )
    avg_power_density_w_m2 = (1000.0 * spec.capacity_factor) / spec.land_m2_per_kw_nameplate

    # For thermal plants (fossil/fission/fusion), 1 W_e delivered requires 1/eta_th W_th generated,
    # all of which eventually enters Earth's heat budget (cooling tower + end-use dissipation).
    waste_heat_ratio = (
        spec.net_waste_heat_per_electric_w
        if spec.net_waste_heat_per_electric_w is not None
        else 1.0 / spec.thermal_efficiency
    )

    return {
        "name": spec.name,
        "crf": crf,
        "capex_usd_per_kwh": capex_comp,
        "fixed_om_usd_per_kwh": fixed_om_comp,
        "variable_om_usd_per_kwh": variable_om_comp,
        "fuel_usd_per_kwh": fuel_comp,
        "firming_grid_usd_per_kwh": firming_grid_comp,
        "total_usd_per_kwh": total_kwh,
        "total_usd_per_mwh": total_kwh * 1000.0,
        "avg_power_density_w_m2": avg_power_density_w_m2,
        "thermal_efficiency": spec.thermal_efficiency,
        "net_waste_heat_w_th_per_w_e": waste_heat_ratio,
    }


def waste_heat_warming_k(
    thermal_power_tw: float,
    climate_sensitivity_k_per_wm2: float = DEFAULT_CLIMATE_SENSITIVITY_K_PER_WM2,
) -> float:
    """Equilibrium global mean surface warming (K) from net anthropogenic thermal power (TW_th)."""
    if thermal_power_tw < 0:
        raise ValueError("thermal_power_tw must be non-negative")
    forcing_w_m2 = (thermal_power_tw * 1e12) / EARTH_SURFACE_AREA_M2
    return forcing_w_m2 * climate_sensitivity_k_per_wm2


def max_power_tw_for_warming(
    delta_t_k: float,
    climate_sensitivity_k_per_wm2: float = DEFAULT_CLIMATE_SENSITIVITY_K_PER_WM2,
) -> float:
    """Maximum steady-state net thermal power (TW_th) before direct waste heat causes delta_t_k."""
    if delta_t_k < 0:
        raise ValueError("delta_t_k must be non-negative")
    if climate_sensitivity_k_per_wm2 <= 0:
        raise ValueError("climate_sensitivity_k_per_wm2 must be positive")
    max_forcing_w_m2 = delta_t_k / climate_sensitivity_k_per_wm2
    return (max_forcing_w_m2 * EARTH_SURFACE_AREA_M2) / 1e12


def max_electric_tw_for_warming(
    delta_t_k: float,
    net_waste_heat_w_th_per_w_e: float,
    climate_sensitivity_k_per_wm2: float = DEFAULT_CLIMATE_SENSITIVITY_K_PER_WM2,
) -> float:
    """Maximum delivered electrical power (TW_e) before direct waste/albedo heat causes delta_t_k."""
    if net_waste_heat_w_th_per_w_e <= 0:
        raise ValueError("net_waste_heat_w_th_per_w_e must be positive")
    return max_power_tw_for_warming(delta_t_k, climate_sensitivity_k_per_wm2) / net_waste_heat_w_th_per_w_e


def default_energy_sources() -> list[EnergySourceSpec]:
    """Standard energy regimes spanning 2026 baseline, flexible & 24/7 solar+BESS, fission, and fusion."""
    # Bottom-up firming for 24/7 sunbelt Solar+BESS delivered to grid:
    # 14h storage @ $65/kWh, 15-yr life, 85% RTE, 1.45x PV overbuild, $0.008/kWh HVDC transmission
    firm_24_7 = compute_solar_bess_firming_usd_per_kwh(
        storage_hours_per_avg_kw=14.0,
        bess_capex_usd_per_kwh=65.0,
        bess_lifetime_years=15.0,
        bess_roundtrip_efficiency=0.85,
        bess_om_fraction=0.02,
        wacc=0.05,
        pv_overbuild_factor=1.45,
        raw_pv_lcoe_usd_per_kwh=0.012,
        transmission_usd_per_kwh=0.008,
    )["total_firming_usd_per_kwh"]

    desert_pv_heat_ratio = solar_albedo_waste_heat_ratio(
        surface_albedo=0.35, pv_albedo=0.10, pv_efficiency=0.25
    )

    return [
        EnergySourceSpec(
            name="2026 Firm Industrial Grid",
            capex_usd_per_kw=1800.0,
            wacc=0.07,
            lifetime_years=30.0,
            capacity_factor=0.55,
            fixed_om_usd_per_kw_yr=35.0,
            variable_om_usd_per_kwh=0.004,
            fuel_usd_per_kwh=0.022,
            firming_and_grid_usd_per_kwh=0.015,
            land_m2_per_kw_nameplate=10.0,
            thermal_efficiency=0.40,
        ),
        EnergySourceSpec(
            name="Mature Solar + BESS (Co-located 92%)",
            capex_usd_per_kw=300.0,
            wacc=0.05,
            lifetime_years=30.0,
            capacity_factor=0.26,
            fixed_om_usd_per_kw_yr=6.0,
            variable_om_usd_per_kwh=0.001,
            fuel_usd_per_kwh=0.0,
            # Co-located 6h BESS + minor overbuild, minimal long-haul transmission
            firming_and_grid_usd_per_kwh=0.010,
            land_m2_per_kw_nameplate=14.0,  # ~18.6 W_e/m^2 delivered
            thermal_efficiency=0.25,
            net_waste_heat_per_electric_w=desert_pv_heat_ratio,
        ),
        EnergySourceSpec(
            name="Mature Solar + BESS (24/7 Firm Grid)",
            capex_usd_per_kw=300.0,
            wacc=0.05,
            lifetime_years=30.0,
            capacity_factor=0.26,
            fixed_om_usd_per_kw_yr=6.0,
            variable_om_usd_per_kwh=0.001,
            fuel_usd_per_kwh=0.0,
            firming_and_grid_usd_per_kwh=firm_24_7,  # ~$0.0256/kWh -> ~$0.038/kWh total 24/7 firm
            land_m2_per_kw_nameplate=14.0 * 1.45,  # Includes 1.45x PV overbuild land (~12.8 W_e/m^2)
            thermal_efficiency=0.25,
            net_waste_heat_per_electric_w=desert_pv_heat_ratio,
        ),
        EnergySourceSpec(
            name="NOAK Modular Fission (SMR)",
            capex_usd_per_kw=3800.0,  # Includes ~10-15% IDC
            wacc=0.06,
            lifetime_years=50.0,
            capacity_factor=0.90,
            fixed_om_usd_per_kw_yr=70.0,
            variable_om_usd_per_kwh=0.003,
            fuel_usd_per_kwh=0.007,
            firming_and_grid_usd_per_kwh=0.008,
            land_m2_per_kw_nameplate=1.5,  # ~600 W_e/m^2 average
            thermal_efficiency=0.35,
        ),
        EnergySourceSpec(
            name="Mature Fusion (Conventional CapEx)",
            capex_usd_per_kw=2800.0,  # Includes IDC
            wacc=0.05,
            lifetime_years=40.0,
            capacity_factor=0.85,
            fixed_om_usd_per_kw_yr=45.0,
            variable_om_usd_per_kwh=0.004,  # Includes periodic first-wall/divertor replacement
            fuel_usd_per_kwh=0.0005,
            firming_and_grid_usd_per_kwh=0.007,
            land_m2_per_kw_nameplate=1.0,  # ~850 W_e/m^2 average
            thermal_efficiency=0.38,  # D-T thermal cycle -> ~2.63 W_th / W_e
        ),
        EnergySourceSpec(
            name="Breakthrough Compact Fusion",
            capex_usd_per_kw=1000.0,  # Includes IDC
            wacc=0.04,
            lifetime_years=40.0,
            capacity_factor=0.90,
            fixed_om_usd_per_kw_yr=20.0,
            variable_om_usd_per_kwh=0.002,
            fuel_usd_per_kwh=0.0003,
            firming_and_grid_usd_per_kwh=0.005,
            land_m2_per_kw_nameplate=0.5,  # ~1800 W_e/m^2 average
            thermal_efficiency=0.60,  # Direct/high-temp energy conversion -> ~1.67 W_th / W_e
        ),
    ]
