"""Freshwater & desalination physical ceilings (SWRO thermodynamic floor + gravity/pumping limit).

Added in Module 1 v1.1 following independent scientific review (A-014).
"""

from __future__ import annotations

from dataclasses import dataclass

from .energy import HOURS_PER_YEAR, capital_recovery_factor

# Thermodynamic minimum separation energy for seawater (~35 g/L NaCl, 50% recovery)
SWRO_THERMODYNAMIC_MIN_KWH_PER_M3 = 1.06
GRAVITY_M_S2 = 9.80665
WATER_DENSITY_KG_PER_M3 = 1000.0
JOULES_PER_KWH = 3.6e6
# Ideal energy to lift 1 m^3 of water by 1,000 m = m*g*h / 3.6e6 = 2.724 kWh/m^3
# At 75% pump+pipe efficiency -> 3.632 kWh/m^3 per 1,000 m elevation lift
IDEAL_LIFT_KWH_PER_M3_PER_KM = (WATER_DENSITY_KG_PER_M3 * GRAVITY_M_S2 * 1000.0) / JOULES_PER_KWH

# Reference household/municipal water demand: ~200 L/person/day = 73 m^3/person/yr
MUNICIPAL_WATER_M3_PER_PERSON_YEAR = 73.0


@dataclass(frozen=True)
class WaterSystemSpec:
    """Bottom-up cost floor for desalinated and pumped freshwater ($/m^3)."""

    name: str
    electricity_usd_per_kwh: float
    desal_kwh_per_m3: float  # Practical SWRO energy (2.2-3.5 kWh/m^3; floor >= 1.06)
    elevation_lift_m: float  # Vertical pumping head inland (m)
    inland_distance_km: float  # Horizontal pipeline conveyance distance (km)
    pump_efficiency: float = 0.75
    plant_capex_usd_per_m3_day: float = 1100.0  # SWRO + intake/outfall CapEx ($/(m^3/day))
    pipeline_capex_usd_per_m3_day_per_100km: float = 450.0  # Conveyance CapEx per 100 km
    wacc: float = 0.05
    lifetime_years: float = 25.0
    capacity_factor: float = 0.90
    om_chem_membrane_usd_per_m3: float = 0.14  # Membranes, chemicals, brine handling, O&M


def compute_water_economics(spec: WaterSystemSpec) -> dict[str, float | str]:
    """Compute energy (kWh/m^3), itemized cost ($/m^3), and monthly per-person municipal cost."""
    if spec.desal_kwh_per_m3 < SWRO_THERMODYNAMIC_MIN_KWH_PER_M3:
        raise ValueError("desal_kwh_per_m3 violates SWRO thermodynamic minimum (1.06 kWh/m^3)")
    if not (0.0 < spec.pump_efficiency <= 1.0):
        raise ValueError("pump_efficiency must be in (0, 1]")
    if spec.elevation_lift_m < 0 or spec.inland_distance_km < 0:
        raise ValueError("elevation_lift_m and inland_distance_km must be non-negative")

    # Pumping energy: gravitational lift + ~0.5 kWh/m^3 friction loss per 100 km horizontal pipe
    lift_kwh_m3 = (IDEAL_LIFT_KWH_PER_M3_PER_KM * (spec.elevation_lift_m / 1000.0)) / spec.pump_efficiency
    friction_kwh_m3 = 0.50 * (spec.inland_distance_km / 100.0)
    total_kwh_m3 = spec.desal_kwh_per_m3 + lift_kwh_m3 + friction_kwh_m3

    energy_usd_m3 = total_kwh_m3 * spec.electricity_usd_per_kwh

    crf = capital_recovery_factor(spec.wacc, spec.lifetime_years)
    total_capex_per_m3_day = spec.plant_capex_usd_per_m3_day + (
        spec.pipeline_capex_usd_per_m3_day_per_100km * (spec.inland_distance_km / 100.0)
    )
    annual_m3_per_capacity = 365.0 * spec.capacity_factor
    capex_usd_m3 = (total_capex_per_m3_day * crf) / annual_m3_per_capacity
    total_usd_m3 = energy_usd_m3 + capex_usd_m3 + spec.om_chem_membrane_usd_per_m3

    # Per-person municipal cost (200 L/day = 6.08 m^3/month)
    monthly_person_usd = total_usd_m3 * (MUNICIPAL_WATER_M3_PER_PERSON_YEAR / 12.0)
    # Global municipal water power for 10B people if 100% desalinated (upper bound)
    tw_for_10b_municipal = (total_kwh_m3 * MUNICIPAL_WATER_M3_PER_PERSON_YEAR * 10e9) / (
        HOURS_PER_YEAR * 1e9
    )

    return {
        "name": spec.name,
        "desal_kwh_per_m3": spec.desal_kwh_per_m3,
        "pumping_kwh_per_m3": lift_kwh_m3 + friction_kwh_m3,
        "total_kwh_per_m3": total_kwh_m3,
        "energy_usd_per_m3": energy_usd_m3,
        "capex_usd_per_m3": capex_usd_m3,
        "om_usd_per_m3": spec.om_chem_membrane_usd_per_m3,
        "total_usd_per_m3": total_usd_m3,
        "monthly_municipal_usd_per_person": monthly_person_usd,
        "tw_for_10b_municipal": tw_for_10b_municipal,
    }


def default_water_systems() -> list[WaterSystemSpec]:
    """Compare coastal SWRO today, abundant-solar coastal SWRO, and high-elevation inland conveyance."""
    return [
        WaterSystemSpec(
            name="Coastal SWRO (2026 Baseline)",
            electricity_usd_per_kwh=0.078,
            desal_kwh_per_m3=3.2,
            elevation_lift_m=50.0,
            inland_distance_km=20.0,
            plant_capex_usd_per_m3_day=1200.0,
            wacc=0.07,
            om_chem_membrane_usd_per_m3=0.16,
        ),
        WaterSystemSpec(
            name="Coastal SWRO (Abundant Solar)",
            electricity_usd_per_kwh=0.022,
            desal_kwh_per_m3=2.3,
            elevation_lift_m=50.0,
            inland_distance_km=20.0,
            plant_capex_usd_per_m3_day=700.0,  # Robotic build + mass membranes
            wacc=0.05,
            om_chem_membrane_usd_per_m3=0.10,
        ),
        WaterSystemSpec(
            name="Inland Arid City (+500m lift, 300km)",
            electricity_usd_per_kwh=0.022,
            desal_kwh_per_m3=2.3,
            elevation_lift_m=500.0,
            inland_distance_km=300.0,
            plant_capex_usd_per_m3_day=700.0,
            wacc=0.05,
            om_chem_membrane_usd_per_m3=0.12,
        ),
        WaterSystemSpec(
            name="Highland Interior (+1500m lift, 600km)",
            electricity_usd_per_kwh=0.016,
            desal_kwh_per_m3=2.1,
            elevation_lift_m=1500.0,
            inland_distance_km=600.0,
            plant_capex_usd_per_m3_day=600.0,
            wacc=0.04,
            om_chem_membrane_usd_per_m3=0.12,
        ),
    ]
