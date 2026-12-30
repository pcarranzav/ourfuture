"""Energy cost floors (LCOE) and planetary waste-heat thermodynamic ceilings.

See docs/decisions-and-assumptions.md entries A-001, A-002, A-003.
"""

from __future__ import annotations

from dataclasses import dataclass

HOURS_PER_YEAR = 8760.0
EARTH_SURFACE_AREA_M2 = 5.10072e14  # m^2
EARTH_INTERCEPTED_SOLAR_TW = 173_000.0  # TW total solar flux intercepted by Earth
CURRENT_GLOBAL_PRIMARY_POWER_TW = 19.5  # TW (~171,000 TWh/yr)
DEFAULT_CLIMATE_SENSITIVITY_K_PER_WM2 = 0.81  # ~3.0 K per 3.7 W/m^2 forcing


@dataclass(frozen=True)
class EnergySourceSpec:
    """Bottom-up engineering parameters for an electricity generation regime."""

    name: str
    capex_usd_per_kw: float  # Installed nameplate capital cost ($/kW)
    wacc: float  # Real weighted average cost of capital (e.g., 0.05)
    lifetime_years: float  # Economic/technical plant lifetime (years)
    capacity_factor: float  # Fraction of 8760 hrs/yr operated at nameplate (0..1]
    fixed_om_usd_per_kw_yr: float  # Fixed O&M ($/kW-yr)
    variable_om_usd_per_kwh: float  # Variable O&M ($/kWh)
    fuel_usd_per_kwh: float  # Fuel cost ($/kWh)
    firming_and_grid_usd_per_kwh: float  # Storage firming, transmission, cooling ($/kWh)
    land_m2_per_kw_nameplate: float  # Direct land footprint per nameplate kW (m^2/kW)
    adds_net_waste_heat: bool = True  # True for nuclear/fossil; False (albedo-only) for solar PV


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


def compute_lcoe(spec: EnergySourceSpec) -> dict[str, float | str | bool]:
    """Return itemized LCOE ($/kWh and $/MWh) and land power density (W/m^2)."""
    if not (0.0 < spec.capacity_factor <= 1.0):
        raise ValueError("capacity_factor must be in (0, 1]")
    if spec.land_m2_per_kw_nameplate <= 0:
        raise ValueError("land_m2_per_kw_nameplate must be positive")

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
        "adds_net_waste_heat": spec.adds_net_waste_heat,
    }


def waste_heat_warming_k(
    thermal_power_tw: float,
    climate_sensitivity_k_per_wm2: float = DEFAULT_CLIMATE_SENSITIVITY_K_PER_WM2,
) -> float:
    """Equilibrium global mean surface warming (K) from direct anthropogenic waste heat.

    Applies to non-solar energy sources (fossil, fission, fusion) that inject net new
    thermal energy into Earth's climate system rather than redistributing incident sunlight.
    """
    if thermal_power_tw < 0:
        raise ValueError("thermal_power_tw must be non-negative")
    forcing_w_m2 = (thermal_power_tw * 1e12) / EARTH_SURFACE_AREA_M2
    return forcing_w_m2 * climate_sensitivity_k_per_wm2


def max_power_tw_for_warming(
    delta_t_k: float,
    climate_sensitivity_k_per_wm2: float = DEFAULT_CLIMATE_SENSITIVITY_K_PER_WM2,
) -> float:
    """Maximum steady-state thermal power (TW) before direct waste heat causes delta_t_k."""
    if delta_t_k < 0:
        raise ValueError("delta_t_k must be non-negative")
    if climate_sensitivity_k_per_wm2 <= 0:
        raise ValueError("climate_sensitivity_k_per_wm2 must be positive")
    max_forcing_w_m2 = delta_t_k / climate_sensitivity_k_per_wm2
    return (max_forcing_w_m2 * EARTH_SURFACE_AREA_M2) / 1e12


def default_energy_sources() -> list[EnergySourceSpec]:
    """Standard set of energy regimes spanning 2026 baseline to mature fusion."""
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
            adds_net_waste_heat=True,
        ),
        EnergySourceSpec(
            name="Mature Solar + BESS (Sunbelt)",
            capex_usd_per_kw=300.0,
            wacc=0.05,
            lifetime_years=30.0,
            capacity_factor=0.26,
            fixed_om_usd_per_kw_yr=6.0,
            variable_om_usd_per_kwh=0.001,
            fuel_usd_per_kwh=0.0,
            firming_and_grid_usd_per_kwh=0.011,
            land_m2_per_kw_nameplate=14.0,  # ~18.6 W/m^2 average delivered
            adds_net_waste_heat=False,
        ),
        EnergySourceSpec(
            name="NOAK Modular Fission (SMR)",
            capex_usd_per_kw=3500.0,
            wacc=0.06,
            lifetime_years=50.0,
            capacity_factor=0.90,
            fixed_om_usd_per_kw_yr=70.0,
            variable_om_usd_per_kwh=0.003,
            fuel_usd_per_kwh=0.007,
            firming_and_grid_usd_per_kwh=0.008,
            land_m2_per_kw_nameplate=1.5,  # ~600 W/m^2 average
            adds_net_waste_heat=True,
        ),
        EnergySourceSpec(
            name="Mature Fusion (Conventional CapEx)",
            capex_usd_per_kw=2500.0,
            wacc=0.05,
            lifetime_years=40.0,
            capacity_factor=0.85,
            fixed_om_usd_per_kw_yr=45.0,
            variable_om_usd_per_kwh=0.002,
            fuel_usd_per_kwh=0.0005,
            firming_and_grid_usd_per_kwh=0.007,
            land_m2_per_kw_nameplate=1.0,  # ~850 W/m^2 average
            adds_net_waste_heat=True,
        ),
        EnergySourceSpec(
            name="Breakthrough Compact Fusion",
            capex_usd_per_kw=900.0,
            wacc=0.04,
            lifetime_years=40.0,
            capacity_factor=0.90,
            fixed_om_usd_per_kw_yr=18.0,
            variable_om_usd_per_kwh=0.001,
            fuel_usd_per_kwh=0.0003,
            firming_and_grid_usd_per_kwh=0.005,
            land_m2_per_kw_nameplate=0.5,  # ~1800 W/m^2 average
            adds_net_waste_heat=True,
        ),
    ]
