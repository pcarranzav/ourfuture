"""Integrated Module 1 scenario runner and Low/Baseline/Optimistic sensitivity bands.

Fixes from v1.0 review:
- Eliminates dead overwritten parameters (`electricity_usd_per_kwh` & `compute_usd_per_hour`)
  by constructing downstream specs directly from upstream calculated outputs.
- Harmonizes robot compute costs cleanly so standalone and integrated runs agree.
- Aligns shelter WACC consistently with each scenario's macro WACC.
- Normalizes the Basic Material Basket to a consistent per-person basis (1 person food +
  1/2.5 share of a 100 m^2 rural dwelling = 40 m^2/person + 300 kWh/mo + 6.1 m^3/mo desal water)
  while also reporting household-level shelter metrics.
- Adds Low / Baseline / Optimistic sensitivity bands per AGENTS.md §3.
"""

from __future__ import annotations

from dataclasses import replace

from .compute import ComputeRegimeSpec, compute_inference_economics, default_compute_regimes
from .energy import (
    CURRENT_GLOBAL_PRIMARY_POWER_TW,
    EnergySourceSpec,
    compute_lcoe,
    compute_solar_bess_firming_usd_per_kwh,
    default_energy_sources,
    max_electric_tw_for_warming,
    max_power_tw_for_warming,
    solar_albedo_waste_heat_ratio,
    waste_heat_warming_k,
)
from .food import FoodSystemSpec, compute_food_economics, default_food_systems
from .robotics import (
    CROSS_PILLAR_COPPER_MT_YR,
    RobotRegimeSpec,
    compute_mineral_bottlenecks,
    compute_robot_hourly_cost,
    default_robot_regimes,
    simulate_fleet_buildout,
)
from .shelter import ShelterArchetypeSpec, compute_shelter_economics, default_shelter_archetypes
from .water import WaterSystemSpec, compute_water_economics, default_water_systems

DAYS_PER_MONTH = 365.0 / 12.0
HOUSEHOLD_SIZE_PERSONS = 2.5  # 100 m^2 home = 40 m^2/person
PERSONAL_ELECTRICITY_KWH_MONTH = 300.0  # Direct residential power per person (3,600 kWh/yr)


def _evaluate_scenario(
    name: str,
    energy_spec: EnergySourceSpec,
    compute_kwargs: dict,
    robot_kwargs: dict,
    food_kwargs: dict,
    water_kwargs: dict,
    shelter_rural_spec: ShelterArchetypeSpec,
    shelter_prime_spec: ShelterArchetypeSpec,
    robot_compute_multiplier: float = 0.45,
    flexible_energy_spec: EnergySourceSpec | None = None,
) -> dict[str, float | str]:
    """Run all six physical pillars cleanly in dependency order without dead overrides.

    When `flexible_energy_spec` is provided (e.g., co-located sunbelt solar+BESS without
    long-haul 24/7 HVDC grid firming), flexible industrial loads (desalination and
    electro-fermentation) draw from that rate while general grid loads use `energy_spec`.
    """
    e = compute_lcoe(energy_spec)
    e_price = float(e["total_usd_per_kwh"])
    e_density = float(e["avg_power_density_w_m2"])

    if flexible_energy_spec is not None:
        ef = compute_lcoe(flexible_energy_spec)
        flex_price = float(ef["total_usd_per_kwh"])
        flex_density = float(ef["avg_power_density_w_m2"])
    else:
        flex_price = e_price
        flex_density = e_density

    c_spec = ComputeRegimeSpec(
        name=name,
        electricity_usd_per_kwh=e_price,
        wacc=energy_spec.wacc,
        **compute_kwargs,
    )
    c = compute_inference_economics(c_spec)

    r_compute_hr = float(c["usd_per_human_cog_hour"]) * robot_compute_multiplier
    r_spec = RobotRegimeSpec(
        name=name,
        electricity_usd_per_kwh=e_price,
        compute_usd_per_hour=r_compute_hr,
        wacc=energy_spec.wacc,
        **robot_kwargs,
    )
    r = compute_robot_hourly_cost(r_spec)

    f_kwargs = dict(food_kwargs)
    if f_kwargs["pathway"] in ("solar_electro_fermentation", "nuclear_electro_fermentation"):
        f_kwargs["energy_land_power_density_w_m2"] = flex_density
    f_spec = FoodSystemSpec(name=name, electricity_usd_per_kwh=flex_price, **f_kwargs)
    f = compute_food_economics(f_spec)

    w_spec = WaterSystemSpec(
        name=name,
        electricity_usd_per_kwh=flex_price,
        wacc=energy_spec.wacc,
        **water_kwargs,
    )
    w = compute_water_economics(w_spec)

    # Align shelter WACC with scenario macro WACC
    sr = compute_shelter_economics(replace(shelter_rural_spec, wacc=energy_spec.wacc))
    sp = compute_shelter_economics(replace(shelter_prime_spec, wacc=energy_spec.wacc))

    # Consistent per-person Basic Material Basket (1 person):
    # Food (30.42 days) + 40 m^2 abundant-land shelter (100 m^2 / 2.5) + 300 kWh/mo + 6.1 m^3 water
    per_person_shelter_rural_mo = float(sr["monthly_amortized_usd"]) / HOUSEHOLD_SIZE_PERSONS
    per_person_basket_mo = (
        float(f["total_usd_per_person_day"]) * DAYS_PER_MONTH
        + per_person_shelter_rural_mo
        + PERSONAL_ELECTRICITY_KWH_MONTH * e_price
        + float(w["monthly_municipal_usd_per_person"])
    )

    return {
        "scenario": name,
        "wacc": energy_spec.wacc,
        "energy_usd_per_kwh": round(e_price, 4),
        "energy_power_density_w_m2": round(e_density, 1),
        "compute_usd_per_1m_tokens": round(float(c["total_usd_per_1m_tokens"]), 5),
        "cognitive_usd_per_human_hr": round(float(c["usd_per_human_cog_hour"]), 6),
        "cognitive_heavy_agentic_usd_hr": round(float(c["usd_per_heavy_agentic_hour"]), 5),
        "robot_usd_per_human_hr": round(float(r["usd_per_human_equiv_hr"]), 2),
        "food_usd_per_person_day": round(float(f["total_usd_per_person_day"]), 2),
        "food_people_per_ha": round(float(f["people_fed_per_ha"]), 1),
        "water_usd_per_m3": round(float(w["total_usd_per_m3"]), 2),
        "shelter_rural_100m2_usd_month": round(float(sr["monthly_amortized_usd"]), 1),
        "shelter_rural_land_share_pct": round(float(sr["positional_land_share_pct"]), 1),
        "shelter_prime_100m2_usd_month": round(float(sp["monthly_amortized_usd"]), 1),
        "prime_land_share_pct": round(float(sp["positional_land_share_pct"]), 1),
        "basic_basket_per_person_usd_month": round(per_person_basket_mo, 1),
    }


def build_integrated_scenarios() -> list[dict[str, float | str]]:
    """Compare four coherent physical regimes across energy, compute, robotics, food, water, shelter."""
    firm_24_7 = compute_solar_bess_firming_usd_per_kwh()["total_firming_usd_per_kwh"]
    desert_albedo_heat = solar_albedo_waste_heat_ratio(0.35, 0.10, 0.25)

    # Note on Solar+BESS scenario electricity: we use 24/7 firm grid ($0.038/kWh) as the
    # macro-economy firm benchmark (co-located flexible compute/fermentation can achieve ~$0.022/kWh,
    # captured in sensitivity bands below!).
    return [
        _evaluate_scenario(
            name="Baseline_2026",
            energy_spec=EnergySourceSpec(
                "2026 Firm Grid", 1800, 0.07, 30, 0.55, 35, 0.004, 0.022, 0.015, 10.0, 0.40
            ),
            compute_kwargs=dict(
                pue=1.20,
                joules_per_token=2.0,
                cluster_capex_usd_per_it_w=45.0,
                hardware_lifetime_years=4.0,
                utilization=0.60,
                non_energy_opex_fraction=0.05,
                bit_ops_per_token=3.0e12,
            ),
            robot_kwargs=dict(
                unit_capex_usd=75_000,
                lifetime_operating_hours=15_000,
                operating_hours_per_year=3_000,
                average_power_kw=0.50,
                annual_maintenance_fraction=0.12,
                uptime_availability=0.80,
                human_equivalence_factor=0.60,
            ),
            food_kwargs=dict(
                pathway="photosynthesis",
                solar_insolation_kwh_m2_yr=1600.0,
                active_solar_fraction=0.45,
                conversion_to_edible_efficiency=0.0070,
                electric_to_edible_efficiency=None,
                non_energy_cost_usd_per_person_day=1.80,
            ),
            water_kwargs=dict(
                desal_kwh_per_m3=3.2,
                elevation_lift_m=50.0,
                inland_distance_km=20.0,
                plant_capex_usd_per_m3_day=1200.0,
                om_chem_membrane_usd_per_m3=0.16,
            ),
            shelter_rural_spec=ShelterArchetypeSpec(
                "Rural 2026", "Rural / New City", "2026", 100, 550, 1200, 20_000, 25_000
            ),
            shelter_prime_spec=ShelterArchetypeSpec(
                "Prime 2026", "Prime Urban Core", "2026", 100, 700, 2100, 15_000, 1_000_000
            ),
        ),
        _evaluate_scenario(
            name="Constrained_Transition",
            energy_spec=EnergySourceSpec(
                "Constrained Grid", 1200, 0.06, 30, 0.45, 25, 0.003, 0.008, 0.016, 10.0, 0.42
            ),
            compute_kwargs=dict(
                pue=1.15,
                joules_per_token=0.25,
                cluster_capex_usd_per_it_w=20.0,
                hardware_lifetime_years=4.5,
                utilization=0.70,
                non_energy_opex_fraction=0.05,
                bit_ops_per_token=9.0e11,
            ),
            robot_kwargs=dict(
                unit_capex_usd=25_000,
                lifetime_operating_hours=20_000,
                operating_hours_per_year=4_000,
                average_power_kw=0.45,
                annual_maintenance_fraction=0.10,
                uptime_availability=0.85,
                human_equivalence_factor=0.90,
            ),
            food_kwargs=dict(
                pathway="photosynthesis",
                solar_insolation_kwh_m2_yr=1600.0,
                active_solar_fraction=0.48,
                conversion_to_edible_efficiency=0.015,
                electric_to_edible_efficiency=None,
                non_energy_cost_usd_per_person_day=1.40,
            ),
            water_kwargs=dict(
                desal_kwh_per_m3=2.7,
                elevation_lift_m=150.0,
                inland_distance_km=100.0,
                plant_capex_usd_per_m3_day=950.0,
                om_chem_membrane_usd_per_m3=0.13,
            ),
            shelter_rural_spec=ShelterArchetypeSpec(
                "Rural Trans", "Rural / New City", "Trans", 100, 420, 600, 15_000, 25_000
            ),
            shelter_prime_spec=ShelterArchetypeSpec(
                "Prime Trans", "Prime Urban Core", "Trans", 100, 520, 1100, 12_000, 1_000_000
            ),
        ),
        _evaluate_scenario(
            name="Abundant_Solar_No_Fusion",
            energy_spec=EnergySourceSpec(
                "24/7 Firm Solar+BESS",
                300,
                0.05,
                30,
                0.26,
                6,
                0.001,
                0.0,
                firm_24_7,
                14.0 * 1.45,
                0.25,
                net_waste_heat_per_electric_w=desert_albedo_heat,
            ),
            flexible_energy_spec=default_energy_sources()[1],  # Co-located solar+BESS ($0.022/kWh) for SWRO/flex loads
            compute_kwargs=dict(
                pue=1.08,
                joules_per_token=0.05,
                cluster_capex_usd_per_it_w=10.0,
                hardware_lifetime_years=5.0,
                utilization=0.80,
                non_energy_opex_fraction=0.04,
                bit_ops_per_token=3.0e11,
            ),
            robot_kwargs=dict(
                unit_capex_usd=12_000,
                lifetime_operating_hours=25_000,
                operating_hours_per_year=5_000,
                average_power_kw=0.38,
                annual_maintenance_fraction=0.07,
                uptime_availability=0.90,
                human_equivalence_factor=1.20,
            ),
            # Automated open-field agriculture remains cheaper and preferred over microbial
            # staples in the no-fusion regime; solar electro-fermentation ($1.26/day at
            # co-located $0.022/kWh, 349 ppl/ha) serves as the physical backstop & feed/protein cap.
            food_kwargs=dict(
                pathway="photosynthesis",
                solar_insolation_kwh_m2_yr=1600.0,
                active_solar_fraction=0.48,
                conversion_to_edible_efficiency=0.0180,
                electric_to_edible_efficiency=None,
                non_energy_cost_usd_per_person_day=1.05,
            ),
            water_kwargs=dict(
                desal_kwh_per_m3=2.3,
                elevation_lift_m=50.0,
                inland_distance_km=20.0,
                plant_capex_usd_per_m3_day=700.0,
                om_chem_membrane_usd_per_m3=0.10,
            ),
            shelter_rural_spec=ShelterArchetypeSpec(
                "Rural Solar", "Rural / New City", "Solar", 100, 300, 200, 10_000, 25_000
            ),
            shelter_prime_spec=ShelterArchetypeSpec(
                "Prime Solar", "Prime Urban Core", "Solar", 100, 380, 320, 8_000, 1_000_000
            ),
        ),
        _evaluate_scenario(
            name="Fusion_Post_Scarcity",
            energy_spec=EnergySourceSpec(
                "Compact Fusion", 1000, 0.04, 40, 0.90, 20, 0.002, 0.0003, 0.005, 0.5, 0.60
            ),
            compute_kwargs=dict(
                pue=1.05,
                joules_per_token=0.005,
                cluster_capex_usd_per_it_w=6.0,
                hardware_lifetime_years=5.0,
                utilization=0.85,
                non_energy_opex_fraction=0.04,
                bit_ops_per_token=1.2e11,
            ),
            robot_kwargs=dict(
                unit_capex_usd=5_000,
                lifetime_operating_hours=30_000,
                operating_hours_per_year=6_000,
                average_power_kw=0.35,
                annual_maintenance_fraction=0.06,
                uptime_availability=0.92,
                human_equivalence_factor=1.50,
            ),
            food_kwargs=dict(
                pathway="nuclear_electro_fermentation",
                solar_insolation_kwh_m2_yr=None,
                active_solar_fraction=None,
                conversion_to_edible_efficiency=None,
                electric_to_edible_efficiency=0.42,
                dac_kwh_per_person_yr=600.0,
                bioreactor_m2_per_person=2.0,
                non_energy_cost_usd_per_person_day=0.60,
            ),
            water_kwargs=dict(
                desal_kwh_per_m3=2.1,
                elevation_lift_m=50.0,
                inland_distance_km=20.0,
                plant_capex_usd_per_m3_day=550.0,
                om_chem_membrane_usd_per_m3=0.08,
            ),
            shelter_rural_spec=ShelterArchetypeSpec(
                "Rural Fusion", "Rural / New City", "Fusion", 100, 240, 120, 7_000, 25_000
            ),
            shelter_prime_spec=ShelterArchetypeSpec(
                "Prime Fusion", "Prime Urban Core", "Fusion", 100, 300, 200, 6_000, 1_000_000
            ),
        ),
    ]


def compute_sensitivity_bands() -> dict[str, dict[str, float]]:
    """Compute Low (Optimistic) / Baseline / High (Conservative) intervals for key 2040s floors.

    Anchored around the Abundant_Solar_No_Fusion regime to give Module 2 credible intervals
    rather than fragile point estimates (AGENTS.md §3).
    """
    # 1. Solar+BESS electricity ($/kWh): co-located flexible vs sunbelt diurnal-firm baseline vs high-WACC/BESS
    e_opt = compute_lcoe(default_energy_sources()[1])["total_usd_per_kwh"]
    e_base = compute_lcoe(default_energy_sources()[2])["total_usd_per_kwh"]
    e_high_raw = compute_lcoe(
        EnergySourceSpec("High-Cost PV Raw", 450, 0.07, 25, 0.22, 10, 0.002, 0.0, 0.0, 24.0, 0.25, 1.0)
    )["total_usd_per_kwh"]
    e_high = compute_lcoe(
        EnergySourceSpec(
            "High-Cost Solar+BESS",
            450,
            0.07,
            25,
            0.22,
            10,
            0.002,
            0.0,
            compute_solar_bess_firming_usd_per_kwh(
                storage_hours_per_avg_kw=18.0,
                bess_capex_usd_per_kwh=100.0,
                wacc=0.07,
                pv_overbuild_factor=1.70,
                raw_pv_lcoe_usd_per_kwh=float(e_high_raw),
                transmission_usd_per_kwh=0.015,
            )["total_firming_usd_per_kwh"],
            24.0,
            0.25,
            net_waste_heat_per_electric_w=1.0,
        )
    )["total_usd_per_kwh"]

    # 2. Cognitive labor ($/human-equiv-hr): 50k tokens optimistic -> 50k baseline -> 500k heavy agentic
    c_opt = compute_inference_economics(
        ComputeRegimeSpec("opt", float(e_opt), 1.05, 0.02, 7.0, 5.0, 0.04, 0.85, 0.04, 50_000, 2e11)
    )["usd_per_human_cog_hour"]
    c_base = compute_inference_economics(
        ComputeRegimeSpec("base", float(e_base), 1.08, 0.05, 10.0, 5.0, 0.05, 0.80, 0.04, 50_000, 3e11)
    )["usd_per_human_cog_hour"]
    c_high = compute_inference_economics(
        ComputeRegimeSpec("high", float(e_high), 1.12, 0.10, 15.0, 4.0, 0.07, 0.70, 0.06, 500_000, 5e11)
    )["usd_per_human_cog_hour"]

    # 3. Physical robot labor ($/human-equiv-hr): $5k bare -> $12k baseline -> $20k w/ integration/supervision
    r_opt = compute_robot_hourly_cost(
        RobotRegimeSpec("opt", 5_000, 30_000, 6_000, 0.35, float(e_opt), 0.06, 0.001, 0.04, 0.92, 1.50)
    )["usd_per_human_equiv_hr"]
    r_base = compute_robot_hourly_cost(
        RobotRegimeSpec("base", 12_000, 25_000, 5_000, 0.38, float(e_base), 0.07, 0.002, 0.05, 0.90, 1.20)
    )["usd_per_human_equiv_hr"]
    r_high = compute_robot_hourly_cost(
        RobotRegimeSpec("high", 20_000, 20_000, 4_200, 0.45, float(e_high), 0.12, 0.05, 0.07, 0.82, 0.95)
    )["usd_per_human_equiv_hr"]

    # 4. Food supply ($/person/day):
    # Optimistic (near-C4 bio-optimized robotic ag) -> Baseline (automated open-field ag) -> Conservative (slower gains / higher-cost backstop)
    f_opt = compute_food_economics(
        FoodSystemSpec("opt", "photosynthesis", 1600, 0.50, 0.030, float(e_opt), None, non_energy_cost_usd_per_person_day=0.85)
    )["total_usd_per_person_day"]
    f_base = compute_food_economics(
        FoodSystemSpec("base", "photosynthesis", 1600, 0.48, 0.018, float(e_opt), None, non_energy_cost_usd_per_person_day=1.05)
    )["total_usd_per_person_day"]
    f_high = compute_food_economics(
        FoodSystemSpec("high", "solar_electro_fermentation", 1900, 1.0, None, float(e_high), 0.25, 900, 12.8, 3.0, 1.45)
    )["total_usd_per_person_day"]

    # 5. Per-person Basic Material Basket ($/person/month, 40 m^2 abundant-land shelter + food + water + 300 kWh)
    sr_opt = compute_shelter_economics(
        ShelterArchetypeSpec("opt", "Rural / New City", "Opt", 100, 240, 120, 7_000, 25_000, wacc=0.04)
    )["monthly_amortized_usd"]
    sr_base = compute_shelter_economics(
        ShelterArchetypeSpec("base", "Rural / New City", "Base", 100, 300, 200, 10_000, 25_000, wacc=0.05)
    )["monthly_amortized_usd"]
    sr_high = compute_shelter_economics(
        ShelterArchetypeSpec("high", "Rural / New City", "High", 100, 420, 450, 18_000, 35_000, wacc=0.07)
    )["monthly_amortized_usd"]

    w_opt = compute_water_economics(
        WaterSystemSpec("opt", float(e_opt), 2.1, 50, 20, plant_capex_usd_per_m3_day=550, wacc=0.04, om_chem_membrane_usd_per_m3=0.08)
    )["monthly_municipal_usd_per_person"]
    w_base = compute_water_economics(
        WaterSystemSpec("base", float(e_opt), 2.3, 50, 20, plant_capex_usd_per_m3_day=700, wacc=0.05, om_chem_membrane_usd_per_m3=0.10)
    )["monthly_municipal_usd_per_person"]
    w_high = compute_water_economics(
        WaterSystemSpec("high", float(e_high), 2.6, 500, 300, plant_capex_usd_per_m3_day=900, wacc=0.07, om_chem_membrane_usd_per_m3=0.14)
    )["monthly_municipal_usd_per_person"]

    basket_opt = float(f_opt) * DAYS_PER_MONTH + float(sr_opt) / HOUSEHOLD_SIZE_PERSONS + PERSONAL_ELECTRICITY_KWH_MONTH * float(e_opt) + float(w_opt)
    basket_base = float(f_base) * DAYS_PER_MONTH + float(sr_base) / HOUSEHOLD_SIZE_PERSONS + PERSONAL_ELECTRICITY_KWH_MONTH * float(e_base) + float(w_base)
    basket_high = float(f_high) * DAYS_PER_MONTH + float(sr_high) / HOUSEHOLD_SIZE_PERSONS + PERSONAL_ELECTRICITY_KWH_MONTH * float(e_high) + float(w_high)

    return {
        "solar_bess_usd_per_kwh": {
            "optimistic": round(float(e_opt), 4),
            "baseline": round(float(e_base), 4),
            "conservative": round(float(e_high), 4),
        },
        "cognitive_usd_per_human_hr": {
            "optimistic": round(float(c_opt), 6),
            "baseline": round(float(c_base), 6),
            "conservative": round(float(c_high), 5),
        },
        "robot_usd_per_human_hr": {
            "optimistic": round(float(r_opt), 2),
            "baseline": round(float(r_base), 2),
            "conservative": round(float(r_high), 2),
        },
        "food_usd_per_person_day": {
            "optimistic": round(float(f_opt), 2),
            "baseline": round(float(f_base), 2),
            "conservative": round(float(f_high), 2),
        },
        "basic_basket_per_person_usd_month": {
            "optimistic": round(basket_opt, 1),
            "baseline": round(basket_base, 1),
            "conservative": round(basket_high, 1),
        },
    }


def build_developing_integrated_scenarios() -> list[dict[str, float | str]]:
    """Run all four Module 1 physical regimes for Developing / Global South economies.

    Tracks BOTH:
      1. Local Subsistence Standard (20 m^2/person basic dwelling, 80 kWh/mo, 100 L/day)
      2. Upgraded OECD-Standard Living (40 m^2/person modern dwelling, 300 kWh/mo, 200 L/day)

    Models realistic developing-world structural differences:
      - Higher real financing cost (+2% WACC risk premium over OECD: 9% -> 8% -> 7% -> 6%).
      - Already-inexpensive local construction labor ($200/m^2 in 2026 vs. $1,200/m^2 in OECD),
        so early transition robotics yield smaller percentage shelter drops than in OECD.
      - Strong sunbelt solar capacity factor (0.29 vs. OECD 0.26) partially offsetting higher WACC.
      - Lower abundant-land cost ($8k per 100 m^2 plot vs. $25k in OECD).
    """
    # Developing raw PV LCOE at 7% WACC & 29% sunbelt CF (passed into firming calc!)
    dev_raw_pv_lcoe = float(
        compute_lcoe(
            EnergySourceSpec(
                "Developing Raw Sunbelt PV", 320, 0.07, 30, 0.29, 6, 0.001, 0.0, 0.0, 14.0, 0.25
            )
        )["total_usd_per_kwh"]
    )
    # Developing sunbelt solar+BESS firming at 7% WACC (vs. OECD 5% WACC)
    dev_firm_solar = compute_solar_bess_firming_usd_per_kwh(
        storage_hours_per_avg_kw=14.0,
        bess_capex_usd_per_kwh=65.0,
        wacc=0.07,
        pv_overbuild_factor=1.40,
        raw_pv_lcoe_usd_per_kwh=dev_raw_pv_lcoe,
        transmission_usd_per_kwh=0.010,
    )["total_firming_usd_per_kwh"]
    desert_albedo_heat = solar_albedo_waste_heat_ratio(0.35, 0.10, 0.25)

    dev_co_solar = compute_lcoe(
        EnergySourceSpec(
            "Developing Sunbelt Solar+BESS Co-located",
            320,
            0.07,
            30,
            0.29,
            6,
            0.001,
            0.0,
            0.010,
            14.0,
            0.25,
            net_waste_heat_per_electric_w=desert_albedo_heat,
        )
    )
    dev_firm_solar_lcoe = compute_lcoe(
        EnergySourceSpec(
            "Developing Sunbelt Solar+BESS 24/7 Firm",
            320,
            0.07,
            30,
            0.29,
            6,
            0.001,
            0.0,
            dev_firm_solar,
            14.0 * 1.40,
            0.25,
            net_waste_heat_per_electric_w=desert_albedo_heat,
        )
    )
    dev_trans_lcoe = compute_lcoe(
        EnergySourceSpec(
            "Developing Constrained Grid",
            1250,
            0.08,
            30,
            0.46,
            26,
            0.003,
            0.009,
            0.018,
            10.0,
            0.42,
        )
    )
    dev_fusion_lcoe = compute_lcoe(
        EnergySourceSpec(
            "Developing Compact Fusion",
            1050,
            0.06,
            40,
            0.90,
            21,
            0.002,
            0.0003,
            0.006,
            0.5,
            0.60,
        )
    )

    configs = [
        dict(
            scenario="Baseline_2026",
            wacc=0.09,
            grid_price=0.090,
            flex_price=0.090,
            food_day=1.30,
            local_water_m3=0.50,
            upgraded_water_spec=WaterSystemSpec(
                "Dev 2026 Upgraded", 0.090, 3.2, 50.0, 20.0, plant_capex_usd_per_m3_day=1250.0, wacc=0.09, om_chem_membrane_usd_per_m3=0.16
            ),
            local_shelter=default_shelter_archetypes()[0],  # Exact match to 2026 reference ($61k, 9% WACC)
            upgraded_shelter=ShelterArchetypeSpec(
                "Dev Modern 2026", "Developing Rural", "2026 Developing", 100.0, 420.0, 350.0, 12_000.0, 8_000.0, wacc=0.09
            ),
        ),
        dict(
            scenario="Constrained_Transition",
            wacc=0.08,
            grid_price=float(dev_trans_lcoe["total_usd_per_kwh"]),
            flex_price=float(dev_trans_lcoe["total_usd_per_kwh"]),
            food_day=1.15,
            local_water_m3=0.46,
            upgraded_water_spec=WaterSystemSpec(
                "Dev Trans Upgraded",
                float(dev_trans_lcoe["total_usd_per_kwh"]),
                2.7,
                150.0,
                100.0,
                plant_capex_usd_per_m3_day=980.0,
                wacc=0.08,
                om_chem_membrane_usd_per_m3=0.13,
            ),
            local_shelter=ShelterArchetypeSpec(
                "Dev Local Trans", "Developing Rural", "Trans", 100.0, 260.0, 185.0, 4_800.0, 8_000.0, 75.0, wacc=0.08
            ),
            upgraded_shelter=ShelterArchetypeSpec(
                "Dev Modern Trans", "Developing Rural", "Trans", 100.0, 360.0, 280.0, 10_000.0, 8_000.0, wacc=0.08
            ),
        ),
        dict(
            scenario="Abundant_Solar_No_Fusion",
            wacc=0.07,
            grid_price=float(dev_firm_solar_lcoe["total_usd_per_kwh"]),
            flex_price=float(dev_co_solar["total_usd_per_kwh"]),
            food_day=0.90,
            local_water_m3=None,  # Uses co-located sunbelt solar SWRO
            upgraded_water_spec=WaterSystemSpec(
                "Dev Solar SWRO",
                float(dev_co_solar["total_usd_per_kwh"]),
                2.3,
                50.0,
                20.0,
                plant_capex_usd_per_m3_day=700.0,
                wacc=0.07,
                om_chem_membrane_usd_per_m3=0.10,
            ),
            local_shelter=default_shelter_archetypes()[4],  # Developing Rural / Peri-Urban (Robotic) ($44k, 7% WACC)
            upgraded_shelter=ShelterArchetypeSpec(
                "Dev Modern Solar", "Developing Rural", "Solar", 100.0, 300.0, 180.0, 8_000.0, 8_000.0, wacc=0.07
            ),
        ),
        dict(
            scenario="Fusion_Post_Scarcity",
            wacc=0.06,
            grid_price=float(dev_fusion_lcoe["total_usd_per_kwh"]),
            flex_price=float(dev_fusion_lcoe["total_usd_per_kwh"]),
            # Developing staple food path ($1.30 -> $1.15 -> $0.90 -> $0.72/day): reflects
            # lower rural land & tropical multi-crop non-energy costs vs. temperate OECD crops,
            # dropping further under automated bio-optimized farming & cheap fertilizer/energy.
            food_day=0.72,
            local_water_m3=None,  # Uses fusion SWRO
            upgraded_water_spec=WaterSystemSpec(
                "Dev Fusion SWRO",
                float(dev_fusion_lcoe["total_usd_per_kwh"]),
                2.1,
                50.0,
                20.0,
                plant_capex_usd_per_m3_day=550.0,
                wacc=0.06,
                om_chem_membrane_usd_per_m3=0.08,
            ),
            local_shelter=ShelterArchetypeSpec(
                "Dev Local Fusion", "Developing Rural", "Fusion", 100.0, 170.0, 80.0, 3_500.0, 8_000.0, 75.0, wacc=0.06
            ),
            upgraded_shelter=ShelterArchetypeSpec(
                "Dev Modern Fusion", "Developing Rural", "Fusion", 100.0, 240.0, 110.0, 6_000.0, 8_000.0, wacc=0.06
            ),
        ),
    ]

    rows: list[dict[str, float | str]] = []
    for cfg in configs:
        sh_loc = compute_shelter_economics(cfg["local_shelter"])
        sh_upg = compute_shelter_economics(cfg["upgraded_shelter"])
        w_upg = compute_water_economics(cfg["upgraded_water_spec"])
        w_loc_m3 = float(cfg["local_water_m3"]) if cfg["local_water_m3"] is not None else float(w_upg["total_usd_per_m3"])

        # Local subsistence basket (20 m^2/person, 80 kWh/mo, 100 L/day = 36.5 m^3/yr)
        loc_shelter_mo = float(sh_loc["monthly_amortized_usd"]) / 5.0
        loc_food_mo = float(cfg["food_day"]) * DAYS_PER_MONTH
        loc_elec_mo = 80.0 * float(cfg["grid_price"])
        loc_water_mo = (36.5 / 12.0) * w_loc_m3
        loc_total_mo = loc_shelter_mo + loc_food_mo + loc_elec_mo + loc_water_mo

        # Upgraded OECD-standard basket in developing country (40 m^2/person, 300 kWh/mo, 200 L/day)
        upg_shelter_mo = float(sh_upg["monthly_amortized_usd"]) / HOUSEHOLD_SIZE_PERSONS
        upg_food_mo = float(cfg["food_day"]) * DAYS_PER_MONTH
        upg_elec_mo = PERSONAL_ELECTRICITY_KWH_MONTH * float(cfg["grid_price"])
        upg_water_mo = float(w_upg["monthly_municipal_usd_per_person"])
        upg_total_mo = upg_shelter_mo + upg_food_mo + upg_elec_mo + upg_water_mo

        rows.append(
            {
                "scenario": cfg["scenario"],
                "wacc": cfg["wacc"],
                "energy_usd_per_kwh": round(float(cfg["grid_price"]), 4),
                "flex_energy_usd_per_kwh": round(float(cfg["flex_price"]), 4),
                "food_usd_per_person_day": round(float(cfg["food_day"]), 2),
                "water_local_usd_per_m3": round(w_loc_m3, 2),
                "water_swro_usd_per_m3": round(float(w_upg["total_usd_per_m3"]), 2),
                "local_shelter_100m2_upfront_usd": round(float(sh_loc["total_upfront_usd"]), 0),
                "local_shelter_per_person_usd_month": round(loc_shelter_mo, 1),
                "local_food_usd_per_person_month": round(loc_food_mo, 1),
                "local_electricity_usd_per_person_month": round(loc_elec_mo, 1),
                "local_water_usd_per_person_month": round(loc_water_mo, 1),
                "local_subsistence_basket_usd_month": round(loc_total_mo, 1),
                "upgraded_shelter_100m2_upfront_usd": round(float(sh_upg["total_upfront_usd"]), 0),
                "upgraded_shelter_per_person_usd_month": round(upg_shelter_mo, 1),
                "upgraded_electricity_usd_per_person_month": round(upg_elec_mo, 1),
                "upgraded_water_usd_per_person_month": round(upg_water_mo, 1),
                "upgraded_oecd_standard_basket_usd_month": round(upg_total_mo, 1),
            }
        )
    return rows


def compute_developing_world_2026_reference() -> dict[str, float | str]:
    """2026 Developing-World / Global-South subsistence benchmark (not US/OECD prices or standards).

    Models local-labor basic shelter (20 m^2/person = 100 m^2 / 5 persons, $480/m^2 build + $5k
    utilities + $8k land at 9% real WACC), local staple diet ($1.30/day), 80 kWh/person/mo
    residential electricity ($0.09/kWh), and 100 L/person/day water ($0.50/m^3).
    """
    dev_shelter = compute_shelter_economics(default_shelter_archetypes()[0])
    shelter_per_person_mo = float(dev_shelter["monthly_amortized_usd"]) / 5.0  # 20 m^2/person
    food_mo = 1.30 * DAYS_PER_MONTH
    elec_mo = 80.0 * 0.09
    water_mo = (36.5 / 12.0) * 0.50  # 100 L/person/day = 36.5 m^3/yr
    total_mo = shelter_per_person_mo + food_mo + elec_mo + water_mo
    return {
        "benchmark": "Developing_World_2026_Subsistence",
        "living_space_m2_per_person": 20.0,
        "electricity_kwh_per_person_month": 80.0,
        "shelter_100m2_upfront_usd": round(float(dev_shelter["total_upfront_usd"]), 0),
        "shelter_per_person_usd_month": round(shelter_per_person_mo, 1),
        "food_usd_per_person_day": 1.30,
        "food_usd_per_person_month": round(food_mo, 1),
        "electricity_usd_per_person_month": round(elec_mo, 1),
        "water_usd_per_person_month": round(water_mo, 1),
        "basic_basket_per_person_usd_month": round(total_mo, 1),
    }


def run_all_scenarios() -> dict:
    """Run all Module 1 sub-models and return a complete serializable dictionary."""
    tw_th_1k = max_power_tw_for_warming(1.0)
    tw_th_2k = max_power_tw_for_warming(2.0)
    return {
        "energy_sources": [compute_lcoe(s) for s in default_energy_sources()],
        "waste_heat_ceilings": {
            "current_primary_power_tw_th": CURRENT_GLOBAL_PRIMARY_POWER_TW,
            "current_warming_k": waste_heat_warming_k(CURRENT_GLOBAL_PRIMARY_POWER_TW),
            "tw_th_for_0_1k": max_power_tw_for_warming(0.1),
            "tw_th_for_1_0k": tw_th_1k,
            "tw_th_for_2_0k": tw_th_2k,
            "tw_e_for_1_0k_thermal_fusion_38pct": max_electric_tw_for_warming(1.0, 1.0 / 0.38),
            "tw_e_for_1_0k_direct_fusion_60pct": max_electric_tw_for_warming(1.0, 1.0 / 0.60),
            "tw_e_for_1_0k_desert_solar_pv": max_electric_tw_for_warming(
                1.0, solar_albedo_waste_heat_ratio(0.35, 0.10, 0.25)
            ),
        },
        "compute_regimes": [compute_inference_economics(c) for c in default_compute_regimes()],
        "robot_regimes": [compute_robot_hourly_cost(r) for r in default_robot_regimes()],
        "robot_buildout": {
            "fast_1_0yr": simulate_fleet_buildout(doubling_time_years=1.0),
            "baseline_1_5yr": simulate_fleet_buildout(doubling_time_years=1.5),
            "slow_2_5yr": simulate_fleet_buildout(doubling_time_years=2.5),
        },
        "mineral_bottlenecks_200m_yr": compute_mineral_bottlenecks(200_000_000.0),
        "cross_pillar_copper_mt_yr": CROSS_PILLAR_COPPER_MT_YR,
        "food_systems": [compute_food_economics(f) for f in default_food_systems()],
        "water_systems": [compute_water_economics(w) for w in default_water_systems()],
        "shelter_archetypes": [compute_shelter_economics(s) for s in default_shelter_archetypes()],
        "developing_world_2026_reference": compute_developing_world_2026_reference(),
        "developing_integrated_scenarios": build_developing_integrated_scenarios(),
        "integrated_scenarios": build_integrated_scenarios(),
        "sensitivity_bands_2040s": compute_sensitivity_bands(),
    }
