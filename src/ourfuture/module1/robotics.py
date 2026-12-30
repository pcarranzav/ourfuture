"""Robotic physical-labor cost floors, buildout lag, and critical mineral ceilings.

See docs/decisions-and-assumptions.md entries A-006, A-007.
"""

from __future__ import annotations

from dataclasses import dataclass

from .energy import capital_recovery_factor

# Reference human physical-labor wages (2026 USD/hr, fully loaded)
HUMAN_PHYSICAL_WAGE_US_USD_HR = 28.0
HUMAN_PHYSICAL_WAGE_GLOBAL_MEDIAN_USD_HR = 5.5

# Bottom-up raw material Bill of Materials for a ~60 kg humanoid / dexterous manipulator
ROBOT_BOM_RAW_MATERIALS_KG = {
    "aluminum_steel_composites": 24.0,
    "copper_windings_wiring": 6.0,
    "ndfeb_magnets_total": 2.0,  # ~0.6 kg NdPr rare-earth oxides/metals inside
    "lithium_battery_pack": 12.0,  # ~2.5 kWh pack -> ~0.5 kg Li metal equivalent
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

# Critical material intensities (kg per robot) vs. ~2025/2026 global annual production (tonnes/yr)
CRITICAL_MINERALS = {
    "Copper": {
        "kg_per_robot": 6.0,
        "global_annual_prod_tonnes": 23_000_000.0,
        "substitutable": "Moderate (aluminum windings possible with mass/efficiency penalty)",
    },
    "Lithium (metal equiv.)": {
        "kg_per_robot": 0.50,
        "global_annual_prod_tonnes": 220_000.0,
        "substitutable": "High (Na-ion batteries or tethered/swappable packs)",
    },
    "NdPr Rare Earths": {
        "kg_per_robot": 0.60,
        "global_annual_prod_tonnes": 75_000.0,
        "substitutable": "High (ferrite, induction, or switched-reluctance motors)",
    },
    "Aluminum": {
        "kg_per_robot": 16.0,
        "global_annual_prod_tonnes": 72_000_000.0,
        "substitutable": "High (steel / carbon composites)",
    },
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
    annual_maintenance_fraction: float  # Annual parts/service as fraction of CapEx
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
    robot_lifetime_years: float = 5.0,
    initial_fleet: float = 50_000.0,
) -> list[dict[str, float | int]]:
    """Simulate annual production and active fleet size under factory scaling limits.

    Uses logistic-capped exponential manufacturing growth with retirement depreciation.
    """
    if doubling_time_years <= 0:
        raise ValueError("doubling_time_years must be positive")
    growth_rate = 2.0 ** (1.0 / doubling_time_years) - 1.0
    fleet = initial_fleet
    prod = initial_annual_production
    trajectory: list[dict[str, float | int]] = []

    for year in range(start_year, end_year + 1):
        retirements = fleet / robot_lifetime_years
        fleet = max(0.0, fleet + prod - retirements)
        trajectory.append(
            {
                "year": year,
                "annual_production": prod,
                "active_fleet": fleet,
                "global_workforce_hours_share_pct": min(
                    100.0, (fleet * 4500.0) / (3.5e9 * 2000.0) * 100.0
                ),
            }
        )
        # Logistic saturation toward max_annual_production
        prod = prod + growth_rate * prod * (1.0 - prod / max_annual_production)

    return trajectory


def compute_mineral_bottlenecks(annual_robot_production: float = 200_000_000.0) -> list[dict]:
    """Evaluate critical mineral demand at target annual robot manufacturing rate."""
    results = []
    for mineral, meta in CRITICAL_MINERALS.items():
        demand_tonnes = (annual_robot_production * meta["kg_per_robot"]) / 1000.0
        pct_of_global = (demand_tonnes / meta["global_annual_prod_tonnes"]) * 100.0
        results.append(
            {
                "mineral": mineral,
                "kg_per_robot": meta["kg_per_robot"],
                "annual_demand_tonnes": demand_tonnes,
                "global_annual_prod_tonnes": meta["global_annual_prod_tonnes"],
                "pct_of_current_global_supply": pct_of_global,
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
            electricity_usd_per_kwh=0.078,
            annual_maintenance_fraction=0.12,
            compute_usd_per_hour=0.15,
            wacc=0.08,
            uptime_availability=0.80,
            human_equivalence_factor=0.60,
        ),
        RobotRegimeSpec(
            name="2035 Automotive-Scale Robot",
            unit_capex_usd=18_000.0,
            lifetime_operating_hours=24_000.0,
            operating_hours_per_year=4_800.0,
            average_power_kw=0.40,
            electricity_usd_per_kwh=0.035,
            annual_maintenance_fraction=0.08,
            compute_usd_per_hour=0.015,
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
            electricity_usd_per_kwh=0.023,
            annual_maintenance_fraction=0.07,
            compute_usd_per_hour=0.002,
            wacc=0.05,
            uptime_availability=0.90,
            human_equivalence_factor=1.20,
        ),
        RobotRegimeSpec(
            name="Robotic Self-Mfg Floor",
            unit_capex_usd=5_000.0,
            lifetime_operating_hours=30_000.0,
            operating_hours_per_year=6_000.0,
            average_power_kw=0.35,
            electricity_usd_per_kwh=0.014,
            annual_maintenance_fraction=0.05,
            compute_usd_per_hour=0.0005,
            wacc=0.04,
            uptime_availability=0.92,
            human_equivalence_factor=1.50,
        ),
    ]
