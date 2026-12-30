"""Integrated Module 1 scenario runner combining all five physical pillars."""

from __future__ import annotations

from .compute import ComputeRegimeSpec, compute_inference_economics, default_compute_regimes
from .energy import (
    CURRENT_GLOBAL_PRIMARY_POWER_TW,
    EnergySourceSpec,
    compute_lcoe,
    default_energy_sources,
    max_power_tw_for_warming,
    waste_heat_warming_k,
)
from .food import FoodSystemSpec, compute_food_economics, default_food_systems
from .robotics import (
    RobotRegimeSpec,
    compute_mineral_bottlenecks,
    compute_robot_hourly_cost,
    default_robot_regimes,
    simulate_fleet_buildout,
)
from .shelter import ShelterArchetypeSpec, compute_shelter_economics, default_shelter_archetypes


def build_integrated_scenarios() -> list[dict[str, float | str]]:
    """Compare four coherent physical regimes across energy, compute, robotics, food, and shelter."""
    configs = [
        (
            "Baseline_2026",
            EnergySourceSpec("2026 Grid", 1800, 0.07, 30, 0.55, 35, 0.004, 0.022, 0.015, 10.0, True),
            ComputeRegimeSpec("2026", 0.078, 1.20, 2.0, 45.0, 4.0, 0.08, 0.60, 0.15),
            RobotRegimeSpec("2026", 75_000, 15_000, 3_000, 0.50, 0.078, 0.12, 0.15, 0.08, 0.80, 0.60),
            FoodSystemSpec("2026", "photosynthesis", 1600, 0.45, 0.0070, 0.078, None, 1.80),
            ShelterArchetypeSpec("Rural", "Rural / New City", "2026", 100, 550, 1200, 25_000),
            ShelterArchetypeSpec("Prime", "Prime Urban Core", "2026", 100, 700, 2100, 1_000_000),
        ),
        (
            "Constrained_Transition",
            EnergySourceSpec("Constrained", 1200, 0.07, 30, 0.45, 25, 0.003, 0.008, 0.014, 10.0, True),
            ComputeRegimeSpec("Constrained", 0.048, 1.15, 0.30, 20.0, 4.0, 0.07, 0.70, 0.12),
            RobotRegimeSpec("Constrained", 25_000, 20_000, 4_000, 0.45, 0.048, 0.10, 0.02, 0.07, 0.85, 0.90),
            FoodSystemSpec("Constrained", "photosynthesis", 1600, 0.48, 0.015, 0.048, None, 1.40),
            ShelterArchetypeSpec("Rural", "Rural / New City", "Trans", 100, 420, 600, 25_000),
            ShelterArchetypeSpec("Prime", "Prime Urban Core", "Trans", 100, 520, 1100, 1_000_000),
        ),
        (
            "Abundant_Solar_No_Fusion",
            EnergySourceSpec("Solar+BESS", 300, 0.05, 30, 0.26, 6, 0.001, 0.0, 0.011, 14.0, False),
            ComputeRegimeSpec("Solar", 0.023, 1.08, 0.05, 8.0, 5.0, 0.05, 0.80, 0.10),
            RobotRegimeSpec("Solar", 12_000, 25_000, 5_000, 0.38, 0.023, 0.07, 0.002, 0.05, 0.90, 1.20),
            FoodSystemSpec("Solar", "electro_fermentation", 2100, 1.0, 0.04375, 0.023, 0.35, 0.85),
            ShelterArchetypeSpec("Rural", "Rural / New City", "Solar", 100, 300, 200, 25_000),
            ShelterArchetypeSpec("Prime", "Prime Urban Core", "Solar", 100, 380, 320, 1_000_000),
        ),
        (
            "Fusion_Post_Scarcity",
            EnergySourceSpec("Compact Fusion", 900, 0.04, 40, 0.90, 18, 0.001, 0.0003, 0.005, 0.5, True),
            ComputeRegimeSpec("Fusion", 0.014, 1.05, 0.005, 3.5, 5.0, 0.04, 0.85, 0.08),
            RobotRegimeSpec("Fusion", 5_000, 30_000, 6_000, 0.35, 0.014, 0.05, 0.0005, 0.04, 0.92, 1.50),
            FoodSystemSpec("Fusion", "electro_fermentation", 2100, 1.0, 0.35, 0.014, 0.42, 0.45),
            ShelterArchetypeSpec("Rural", "Rural / New City", "Fusion", 100, 240, 120, 25_000),
            ShelterArchetypeSpec("Prime", "Prime Urban Core", "Fusion", 100, 300, 200, 1_000_000),
        ),
    ]

    rows: list[dict[str, float | str]] = []
    for name, e_spec, c_spec, r_spec, f_spec, s_rural, s_prime in configs:
        e = compute_lcoe(e_spec)
        # Re-bind electricity price cleanly to the energy module's calculated LCOE
        e_price = float(e["total_usd_per_kwh"])
        c = compute_inference_economics(
            ComputeRegimeSpec(
                name=c_spec.name,
                electricity_usd_per_kwh=e_price,
                pue=c_spec.pue,
                joules_per_token=c_spec.joules_per_token,
                cluster_capex_usd_per_it_w=c_spec.cluster_capex_usd_per_it_w,
                hardware_lifetime_years=c_spec.hardware_lifetime_years,
                wacc=c_spec.wacc,
                utilization=c_spec.utilization,
                non_energy_opex_fraction=c_spec.non_energy_opex_fraction,
            )
        )
        r = compute_robot_hourly_cost(
            RobotRegimeSpec(
                name=r_spec.name,
                unit_capex_usd=r_spec.unit_capex_usd,
                lifetime_operating_hours=r_spec.lifetime_operating_hours,
                operating_hours_per_year=r_spec.operating_hours_per_year,
                average_power_kw=r_spec.average_power_kw,
                electricity_usd_per_kwh=e_price,
                annual_maintenance_fraction=r_spec.annual_maintenance_fraction,
                compute_usd_per_hour=float(c["usd_per_human_cog_hour"]) * 0.2,
                wacc=r_spec.wacc,
                uptime_availability=r_spec.uptime_availability,
                human_equivalence_factor=r_spec.human_equivalence_factor,
            )
        )
        f = compute_food_economics(
            FoodSystemSpec(
                name=f_spec.name,
                pathway=f_spec.pathway,
                solar_insolation_kwh_m2_yr=f_spec.solar_insolation_kwh_m2_yr,
                active_solar_fraction=f_spec.active_solar_fraction,
                conversion_to_edible_efficiency=f_spec.conversion_to_edible_efficiency,
                electricity_usd_per_kwh=e_price,
                electric_to_edible_efficiency=f_spec.electric_to_edible_efficiency,
                non_energy_cost_usd_per_person_day=f_spec.non_energy_cost_usd_per_person_day,
            )
        )
        sr = compute_shelter_economics(s_rural)
        sp = compute_shelter_economics(s_prime)

        # Basic monthly material subsistence basket (food + abundant rural shelter + 500 kWh/mo power)
        basic_basket_usd_month = (
            float(f["total_usd_per_person_day"]) * 30.0
            + float(sr["monthly_amortized_usd"])
            + 500.0 * e_price
        )

        rows.append(
            {
                "scenario": name,
                "energy_usd_per_kwh": round(e_price, 4),
                "energy_power_density_w_m2": round(float(e["avg_power_density_w_m2"]), 1),
                "compute_usd_per_1m_tokens": round(float(c["total_usd_per_1m_tokens"]), 5),
                "cognitive_usd_per_human_hr": round(float(c["usd_per_human_cog_hour"]), 6),
                "robot_usd_per_human_hr": round(float(r["usd_per_human_equiv_hr"]), 3),
                "food_usd_per_person_day": round(float(f["total_usd_per_person_day"]), 2),
                "food_people_per_ha": round(float(f["people_fed_per_ha"]), 1),
                "shelter_rural_usd_month": round(float(sr["monthly_amortized_usd"]), 1),
                "shelter_prime_urban_usd_month": round(float(sp["monthly_amortized_usd"]), 1),
                "prime_land_share_pct": round(float(sp["positional_land_share_pct"]), 1),
                "basic_material_basket_usd_month": round(basic_basket_usd_month, 1),
            }
        )

    return rows


def run_all_scenarios() -> dict:
    """Run all Module 1 sub-models and return a complete serializable dictionary."""
    return {
        "energy_sources": [compute_lcoe(s) for s in default_energy_sources()],
        "waste_heat_ceilings": {
            "current_primary_power_tw": CURRENT_GLOBAL_PRIMARY_POWER_TW,
            "current_warming_k": waste_heat_warming_k(CURRENT_GLOBAL_PRIMARY_POWER_TW),
            "tw_for_0_1k": max_power_tw_for_warming(0.1),
            "tw_for_1_0k": max_power_tw_for_warming(1.0),
            "tw_for_2_0k": max_power_tw_for_warming(2.0),
        },
        "compute_regimes": [compute_inference_economics(c) for c in default_compute_regimes()],
        "robot_regimes": [compute_robot_hourly_cost(r) for r in default_robot_regimes()],
        "robot_buildout": {
            "fast_1_0yr": simulate_fleet_buildout(doubling_time_years=1.0),
            "baseline_1_5yr": simulate_fleet_buildout(doubling_time_years=1.5),
            "slow_2_5yr": simulate_fleet_buildout(doubling_time_years=2.5),
        },
        "mineral_bottlenecks_200m_yr": compute_mineral_bottlenecks(200_000_000.0),
        "food_systems": [compute_food_economics(f) for f in default_food_systems()],
        "shelter_archetypes": [compute_shelter_economics(s) for s in default_shelter_archetypes()],
        "integrated_scenarios": build_integrated_scenarios(),
    }
