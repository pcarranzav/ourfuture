"""Robotic physical-labor cost floors, continuous cohort buildout, and mineral budgets.

Fixes from v1.0 review:
- Replaces discrete Euler logistic map with exact continuous-time logistic ODE (stable for any T_double > 0).
- Replaces exponential fleet attrition (fleet / L) with exact L-year cohort retirement.
- Corrects Li-ion stoichiometry to 0.25 kg Li metal per 2.5 kWh pack (~0.10 kg/kWh; notes 1 mid-life swap).
- Adds closed-loop recycling steady-state view alongside ramp-up virgin demand, plus cross-pillar Copper check.

See docs/decisions-and-assumptions.md entries A-006, A-007.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .energy import capital_recovery_factor

# Reference human physical-labor wages (2026 USD/hr, fully loaded)
HUMAN_PHYSICAL_WAGE_US_USD_HR = 28.0
HUMAN_PHYSICAL_WAGE_GLOBAL_MEDIAN_USD_HR = 5.5

# Global human labor-hour benchmarks
GLOBAL_ALL_WORKERS = 3.5e9
GLOBAL_PHYSICAL_WORKERS = 2.0e9
HUMAN_WORK_HOURS_PER_YEAR = 2000.0

# Bottom-up raw material Bill of Materials for a ~60 kg humanoid / dexterous manipulator
ROBOT_BOM_RAW_MATERIALS_KG = {
    "aluminum_steel_composites": 24.0,
    "copper_windings_wiring": 6.0,
    "ndfeb_magnets_total": 2.0,  # ~0.60 kg NdPr rare-earth metals inside
    "lithium_battery_pack": 12.0,  # ~2.5 kWh pack -> ~0.25 kg Li metal (~0.10 kg/kWh)
    "bearings_gears_polymers": 12.0,
    "silicon_sensors_pcbs": 4.0,
}

ROBOT_RAW_MATERIAL_COST_USD = {
    "aluminum_steel_composites": 160.0,
    "copper_windings_wiring": 65.0,
    "ndfeb_magnets_total": 180.0,
    "lithium_battery_pack": 250.0,
    "bearings_gears_polymers": 180.0,
    "silicon_sensors_pcbs": 215.0,
}  # Sum = $1,050 raw material floor

# Critical material intensities (kg per initial robot build; Li reflects 1 initial 2.5 kWh pack)
# vs. ~2025/2026 global annual mined/refined production (tonnes/yr)
CRITICAL_MINERALS = {
    "Copper (robots only)": {
        "kg_per_robot": 6.0,
        "global_annual_prod_tonnes": 23_000_000.0,
        "recycling_rate_steady_state": 0.85,
        "substitutable": "Moderate (Al windings possible with mass/efficiency penalty)",
    },
    "Lithium (1 pack, 2.5 kWh)": {
        "kg_per_robot": 0.25,  # ~0.10 kg Li metal / kWh
        "global_annual_prod_tonnes": 220_000.0,
        "recycling_rate_steady_state": 0.85,
        "substitutable": "High (Na-ion batteries or tethered/swappable packs)",
    },
    "NdPr Rare Earths": {
        "kg_per_robot": 0.60,
        "global_annual_prod_tonnes": 75_000.0,
        "recycling_rate_steady_state": 0.80,
        "substitutable": "High (ferrite, induction, or switched-reluctance motors)",
    },
    "Aluminum": {
        "kg_per_robot": 16.0,
        "global_annual_prod_tonnes": 72_000_000.0,
        "recycling_rate_steady_state": 0.90,
        "substitutable": "High (steel / carbon composites)",
    },
}

# Cross-pillar annual copper demand during rapid electrification + AI + robotics buildout (Mt/yr)
CROSS_PILLAR_COPPER_MT_YR = {
    "Current baseline (all uses, 2026)": 23.0,
    "Grid & Solar/BESS expansion (+5 TW/yr)": 12.0,
    "AI datacenters & power delivery": 2.5,
    "Robotics ramp (200M units/yr)": 1.2,
}


@dataclass(frozen=True)
class RobotRegimeSpec:
    """Unit economics for a general-purpose physical robot."""

    name: str
    unit_capex_usd: float  # Manufactured unit cost ($)
    lifetime_operating_hours: float  # Total active operating hours before overhaul/scrap
    operating_hours_per_year: float  # Scheduled operating hours per year
    average_power_kw: float  # Average electrical draw while working (kW)
    electricity_usd_per_kwh: float
    annual_maintenance_fraction: float  # Annual parts/service/charging overhead as fraction of CapEx
    compute_usd_per_hour: float  # Inference / control compute cost ($/hr)
    wacc: float
    uptime_availability: float  # Fraction of scheduled hours productively working
    human_equivalence_factor: float  # Productivity relative to 1 human worker-hour


def compute_robot_hourly_cost(spec: RobotRegimeSpec) -> dict[str, float | str]:
    """Compute amortized hourly and human-equivalent physical-labor cost ($/hr)."""
    if spec.lifetime_operating_hours <= 0 or spec.operating_hours_per_year <= 0:
        raise ValueError("operating hours must be positive")
    if not (0.0 < spec.uptime_availability <= 1.0):
        raise ValueError("uptime_availability must be in (0, 1]")
    if spec.human_equivalence_factor <= 0:
        raise ValueError("human_equivalence_factor must be positive")
    if spec.unit_capex_usd < 0:
        raise ValueError("unit_capex_usd must be non-negative")

    lifetime_years = spec.lifetime_operating_hours / spec.operating_hours_per_year
    crf = capital_recovery_factor(spec.wacc, lifetime_years)

    annual_capex_usd = spec.unit_capex_usd * crf
    annual_maint_usd = spec.unit_capex_usd * spec.annual_maintenance_fraction
    productive_hours_per_year = spec.operating_hours_per_year * spec.uptime_availability

    capex_per_hr = annual_capex_usd / productive_hours_per_year
    maint_per_hr = annual_maint_usd / productive_hours_per_year
    energy_per_hr = spec.average_power_kw * spec.electricity_usd_per_kwh
    compute_per_hr = spec.compute_usd_per_hour

    total_per_robot_hr = capex_per_hr + maint_per_hr + energy_per_hr + compute_per_hr
    usd_per_human_equiv_hr = total_per_robot_hr / spec.human_equivalence_factor

    return {
        "name": spec.name,
        "lifetime_years": lifetime_years,
        "capex_usd_per_hr": capex_per_hr,
        "maintenance_usd_per_hr": maint_per_hr,
        "energy_usd_per_hr": energy_per_hr,
        "compute_usd_per_hr": compute_per_hr,
        "total_usd_per_robot_hr": total_per_robot_hr,
        "usd_per_human_equiv_hr": usd_per_human_equiv_hr,
        "cheaper_than_us_human_x": HUMAN_PHYSICAL_WAGE_US_USD_HR / usd_per_human_equiv_hr,
        "cheaper_than_global_human_x": HUMAN_PHYSICAL_WAGE_GLOBAL_MEDIAN_USD_HR
        / usd_per_human_equiv_hr,
        "raw_bom_floor_usd": sum(ROBOT_RAW_MATERIAL_COST_USD.values()),
    }


def simulate_fleet_buildout(
    start_year: int = 2026,
    end_year: int = 2050,
    initial_annual_production: float = 50_000.0,
    doubling_time_years: float = 1.5,
    max_annual_production: float = 300_000_000.0,  # ~3x global auto production
    robot_lifetime_years: int = 5,
    initial_fleet: float = 50_000.0,
) -> list[dict[str, float | int]]:
    """Simulate annual production and active fleet size with exact logistic ODE & cohort retirement.

    Production follows the closed-form continuous logistic trajectory:
        P(t) = K / (1 + (K / P0 - 1) * exp(-r * t)),  r = ln(2) / doubling_time_years
    which is strictly monotonic and bounded in (0, K] for any doubling_time_years > 0.
    Active fleet tracks exact L-year production cohorts (no premature year-1 retirement).
    """
    if doubling_time_years <= 0:
        raise ValueError("doubling_time_years must be positive")
    if initial_annual_production <= 0 or max_annual_production <= 0:
        raise ValueError("production rates must be positive")
    if robot_lifetime_years < 1:
        raise ValueError("robot_lifetime_years must be >= 1")

    r = math.log(2.0) / doubling_time_years
    k = max_annual_production
    p0 = min(initial_annual_production, k)
    ratio = (k / p0) - 1.0

    # Pre-2026 cohort evenly spread over prior lifetime so initial fleet retires smoothly
    cohorts: list[float] = [initial_fleet / robot_lifetime_years] * robot_lifetime_years
    trajectory: list[dict[str, float | int]] = []

    for idx, year in enumerate(range(start_year, end_year + 1)):
        prod = k / (1.0 + ratio * math.exp(-r * idx))
        cohorts.pop(0)  # Retire oldest cohort
        cohorts.append(prod)  # Add current year's cohort
        fleet = sum(cohorts)

        robot_hours_yr = fleet * 4500.0
        all_workforce_pct = min(100.0, robot_hours_yr / (GLOBAL_ALL_WORKERS * HUMAN_WORK_HOURS_PER_YEAR) * 100.0)
        phys_workforce_pct = min(
            100.0, robot_hours_yr / (GLOBAL_PHYSICAL_WORKERS * HUMAN_WORK_HOURS_PER_YEAR) * 100.0
        )

        trajectory.append(
            {
                "year": year,
                "annual_production": prod,
                "active_fleet": fleet,
                "global_all_workforce_hours_share_pct": all_workforce_pct,
                "global_physical_workforce_hours_share_pct": phys_workforce_pct,
            }
        )

    return trajectory


def compute_mineral_bottlenecks(annual_robot_production: float = 200_000_000.0) -> list[dict]:
    """Evaluate ramp-up (virgin) and steady-state (recycled) critical mineral demand."""
    if annual_robot_production < 0:
        raise ValueError("annual_robot_production must be non-negative")
    results = []
    for mineral, meta in CRITICAL_MINERALS.items():
        gross_demand_tonnes = (annual_robot_production * meta["kg_per_robot"]) / 1000.0
        virgin_steady_tonnes = gross_demand_tonnes * (1.0 - meta["recycling_rate_steady_state"])
        pct_gross = (gross_demand_tonnes / meta["global_annual_prod_tonnes"]) * 100.0
        pct_steady_virgin = (virgin_steady_tonnes / meta["global_annual_prod_tonnes"]) * 100.0
        results.append(
            {
                "mineral": mineral,
                "kg_per_robot": meta["kg_per_robot"],
                "gross_ramp_demand_tonnes": gross_demand_tonnes,
                "steady_state_virgin_tonnes": virgin_steady_tonnes,
                "global_annual_prod_tonnes": meta["global_annual_prod_tonnes"],
                "pct_of_current_global_supply_ramp": pct_gross,
                "pct_of_current_global_supply_steady_recycled": pct_steady_virgin,
                "recycling_rate_steady_state": meta["recycling_rate_steady_state"],
                "substitutable": meta["substitutable"],
            }
        )
    return results


def default_robot_regimes() -> list[RobotRegimeSpec]:
    """Progression from 2026 early humanoids to self-manufacturing steady state."""
    return [
        RobotRegimeSpec(
            name="2026 Early Commercial Humanoid",
            unit_capex_usd=75_000.0,
            lifetime_operating_hours=15_000.0,
            operating_hours_per_year=3_000.0,
            average_power_kw=0.50,
            electricity_usd_per_kwh=0.0784,
            annual_maintenance_fraction=0.12,
            compute_usd_per_hour=0.038,  # Matches 0.45x 2026 baseline cognitive-hr control loop
            wacc=0.07,
            uptime_availability=0.80,
            human_equivalence_factor=0.60,
        ),
        RobotRegimeSpec(
            name="2035 Automotive-Scale Robot",
            unit_capex_usd=18_000.0,
            lifetime_operating_hours=24_000.0,
            operating_hours_per_year=4_800.0,
            average_power_kw=0.40,
            electricity_usd_per_kwh=0.038,
            annual_maintenance_fraction=0.08,
            compute_usd_per_hour=0.005,
            wacc=0.06,
            uptime_availability=0.88,
            human_equivalence_factor=1.05,
        ),
        RobotRegimeSpec(
            name="Abundant Solar + Mass Robotics",
            unit_capex_usd=12_000.0,
            lifetime_operating_hours=25_000.0,
            operating_hours_per_year=5_000.0,
            average_power_kw=0.38,
            electricity_usd_per_kwh=0.030,  # Blended firm+flexible power
            annual_maintenance_fraction=0.07,
            compute_usd_per_hour=0.001,
            wacc=0.05,
            uptime_availability=0.90,
            human_equivalence_factor=1.20,
        ),
        RobotRegimeSpec(
            name="Robotic Self-Mfg Floor (Bare Hardware)",
            unit_capex_usd=5_000.0,
            lifetime_operating_hours=30_000.0,
            operating_hours_per_year=6_000.0,
            average_power_kw=0.35,
            electricity_usd_per_kwh=0.016,
            annual_maintenance_fraction=0.06,  # Includes dock/fleet maintenance
            compute_usd_per_hour=0.0002,
            wacc=0.04,
            uptime_availability=0.92,
            human_equivalence_factor=1.50,
        ),
    ]
