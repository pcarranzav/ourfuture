"""Comprehensive unit tests, conservation laws, stability & consistency checks for Module 1."""

from __future__ import annotations

from pathlib import Path

import pytest

from ourfuture.module1.compute import (
    LANDAUER_J_PER_BIT_300K,
    ComputeRegimeSpec,
    compute_inference_economics,
    default_compute_regimes,
)
from ourfuture.module1.energy import (
    CURRENT_GLOBAL_PRIMARY_POWER_TW,
    EnergySourceSpec,
    capital_recovery_factor,
    compute_lcoe,
    compute_solar_bess_firming_usd_per_kwh,
    default_energy_sources,
    max_electric_tw_for_warming,
    max_power_tw_for_warming,
    solar_albedo_waste_heat_ratio,
    waste_heat_warming_k,
)
from ourfuture.module1.food import (
    KCAL_PER_PERSON_PER_YEAR,
    KWH_FOOD_PER_PERSON_PER_YEAR,
    FoodSystemSpec,
    compute_food_economics,
    default_food_systems,
)
from ourfuture.module1.plots import generate_all_plots
from ourfuture.module1.robotics import (
    ROBOT_RAW_MATERIAL_COST_USD,
    RobotRegimeSpec,
    compute_mineral_bottlenecks,
    compute_robot_hourly_cost,
    default_robot_regimes,
    simulate_fleet_buildout,
)
from ourfuture.module1.scenarios import compute_sensitivity_bands, run_all_scenarios
from ourfuture.module1.shelter import (
    ShelterArchetypeSpec,
    compute_shelter_economics,
    default_shelter_archetypes,
)
from ourfuture.module1.water import (
    SWRO_THERMODYNAMIC_MIN_KWH_PER_M3,
    WaterSystemSpec,
    compute_water_economics,
    default_water_systems,
)


def test_crf_and_validation_guards() -> None:
    assert capital_recovery_factor(0.0, 20.0) == pytest.approx(0.05)
    assert capital_recovery_factor(0.05, 20.0) > 0.05
    with pytest.raises(ValueError):
        capital_recovery_factor(-0.01, 20.0)
    with pytest.raises(ValueError):
        capital_recovery_factor(0.05, 0.0)


def test_energy_lcoe_identity_albedo_and_thermal_efficiency() -> None:
    for spec in default_energy_sources():
        out = compute_lcoe(spec)
        # Exact additive identity
        parts_sum = (
            float(out["capex_usd_per_kwh"])
            + float(out["fixed_om_usd_per_kwh"])
            + float(out["variable_om_usd_per_kwh"])
            + float(out["fuel_usd_per_kwh"])
            + float(out["firming_grid_usd_per_kwh"])
        )
        assert float(out["total_usd_per_kwh"]) == pytest.approx(parts_sum, rel=1e-12)
        assert float(out["total_usd_per_kwh"]) > 0.005

    # Waste heat roundtrip & thermal-to-electric ratio
    tw_th_1k = max_power_tw_for_warming(1.0)
    assert waste_heat_warming_k(tw_th_1k) == pytest.approx(1.0, rel=1e-9)
    assert tw_th_1k > 20.0 * CURRENT_GLOBAL_PRIMARY_POWER_TW

    tw_e_dt = max_electric_tw_for_warming(1.0, 1.0 / 0.38)
    assert tw_e_dt == pytest.approx(tw_th_1k * 0.38, rel=1e-9)

    # Desert PV albedo warming ~1.0 W_th / W_e for (0.35 - 0.10) / 0.25
    assert solar_albedo_waste_heat_ratio(0.35, 0.10, 0.25) == pytest.approx(1.0)
    # 24/7 firming cost is meaningful (> $0.02/kWh)
    firm = compute_solar_bess_firming_usd_per_kwh()
    assert firm["total_firming_usd_per_kwh"] > 0.020


def test_compute_landauer_and_monotonicity() -> None:
    for c in default_compute_regimes():
        r = compute_inference_economics(c)
        assert float(r["j_per_bit_op"]) > LANDAUER_J_PER_BIT_300K
        assert float(r["landauer_multiple_300k"]) > 1e6
        assert float(r["total_usd_per_1m_tokens"]) == pytest.approx(
            float(r["energy_usd_per_1m_tokens"]) + float(r["hardware_usd_per_1m_tokens"]),
            rel=1e-12,
        )

    low_e = ComputeRegimeSpec("low", 0.01, 1.1, 0.1, 10.0, 4.0, 0.05, 0.8, 0.05)
    high_e = ComputeRegimeSpec("high", 0.10, 1.1, 0.1, 10.0, 4.0, 0.05, 0.8, 0.05)
    assert compute_inference_economics(low_e)["total_usd_per_1m_tokens"] < compute_inference_economics(
        high_e
    )["total_usd_per_1m_tokens"]

    with pytest.raises(ValueError):
        compute_inference_economics(ComputeRegimeSpec("bad", 0.05, 0.9, 1.0, 10.0, 4.0, 0.05, 0.8, 0.05))


def test_robotics_stability_cohort_and_minerals() -> None:
    regimes = [compute_robot_hourly_cost(r) for r in default_robot_regimes()]
    assert regimes[-1]["usd_per_human_equiv_hr"] < regimes[0]["usd_per_human_equiv_hr"] * 0.05
    assert regimes[-1]["usd_per_human_equiv_hr"] < 0.50
    assert sum(ROBOT_RAW_MATERIAL_COST_USD.values()) > 500.0

    # Stability test: fast doubling < 1.0 yr must stay strictly monotonic and <= K (no logistic chaos!)
    cap = 300_000_000.0
    ultra_fast = simulate_fleet_buildout(doubling_time_years=0.4, max_annual_production=cap)
    prods = [row["annual_production"] for row in ultra_fast]
    assert all(0 < p <= cap + 1e-6 for p in prods)
    assert all(prods[i] <= prods[i + 1] + 1e-6 for i in range(len(prods) - 1))

    # Cohort retirement check: steady-state fleet at cap over 5-yr lifetime == 5 * cap
    assert ultra_fast[-1]["active_fleet"] == pytest.approx(5.0 * cap, rel=1e-3)

    # Mineral check: NdPr > 100% during virgin ramp, dramatically lower in closed-loop steady state
    minerals = {m["mineral"]: m for m in compute_mineral_bottlenecks(200_000_000.0)}
    assert minerals["NdPr Rare Earths"]["pct_of_current_global_supply_ramp"] > 100.0
    assert (
        minerals["NdPr Rare Earths"]["pct_of_current_global_supply_steady_recycled"]
        < 0.25 * minerals["NdPr Rare Earths"]["pct_of_current_global_supply_ramp"]
    )


def test_food_conservation_pv_reconciliation_and_fusion_land() -> None:
    systems = {f["name"]: f for f in [compute_food_economics(s) for s in default_food_systems()]}
    modern = systems["Modern High-Yield Corn (12 t/ha)"]["people_fed_per_ha"]
    auto_ag = systems["Automated Open-Field Crops (Robotic + Bio)"]
    c4_ceiling = systems["C4 Temperate Ceiling (Speed of Light)"]["people_fed_per_ha"]
    solar_ferm = systems["Solar PV + Fermentation (Backstop / Feed)"]
    fusion_ferm = systems["Fusion + Fermentation (Backstop / Protein)"]

    assert 3.0 < (c4_ceiling / modern) < 7.0
    # Automated open-field staples beat solar fermentation on cost (real adoption economics!)
    assert auto_ag["total_usd_per_person_day"] < solar_ferm["total_usd_per_person_day"]
    # Reconciled to 18.57 W/m^2 + DAC overhead -> still ~1.7x above C4 open-field ceiling
    assert 1.5 * c4_ceiling < solar_ferm["people_fed_per_ha"] < 3.0 * c4_ceiling
    # Fusion food must NOT report a fake solar conversion percentage
    assert fusion_ferm["net_solar_to_edible_pct"] is None
    assert fusion_ferm["people_fed_per_ha"] > solar_ferm["people_fed_per_ha"] * 5.0

    # Energy conservation identity for electro-fermentation:
    # elec_kwh/person/yr == (KWH_FOOD / eff) + dac_kwh
    spec = default_food_systems()[5]
    out = compute_food_economics(spec)
    expected_kwh = KWH_FOOD_PER_PERSON_PER_YEAR / spec.electric_to_edible_efficiency + spec.dac_kwh_per_person_yr
    assert out["elec_kwh_per_person_yr"] == pytest.approx(expected_kwh, rel=1e-9)
    assert out["edible_mkcal_per_ha_yr"] * 1e6 == pytest.approx(
        out["people_fed_per_ha"] * KCAL_PER_PERSON_PER_YEAR, rel=1e-9
    )


def test_shelter_non_depreciating_land_carry() -> None:
    spec = ShelterArchetypeSpec("Test", "Prime Urban Core", "2026", 100.0, 500.0, 500.0, 0.0, 1_000_000.0, wacc=0.05)
    out = compute_shelter_economics(spec)
    # Non-depreciating land monthly carry must equal land * wacc / 12 exactly (NOT CRF!)
    assert out["monthly_land_carry_usd"] == pytest.approx(1_000_000.0 * 0.05 / 12.0, rel=1e-12)
    assert out["monthly_amortized_usd"] == pytest.approx(
        out["monthly_structure_usd"] + out["monthly_land_carry_usd"], rel=1e-12
    )

    archetypes = {s["name"]: s for s in [compute_shelter_economics(a) for a in default_shelter_archetypes()]}
    assert archetypes["Global Prime Urban Core (Robotic)"]["positional_land_share_pct"] > 90.0
    assert archetypes["Abundant-Land Modern Home (Robotic)"]["total_upfront_usd"] < 100_000.0
    assert archetypes["Developing Rural / Peri-Urban (2026)"]["total_upfront_usd"] < 75_000.0
    assert (
        archetypes["Developing Rural / Peri-Urban (Robotic)"]["total_upfront_usd"]
        < archetypes["Developing Rural / Peri-Urban (2026)"]["total_upfront_usd"]
    )


def test_water_thermodynamic_floor_and_gravity_penalty() -> None:
    systems = {w["name"]: w for w in [compute_water_economics(s) for s in default_water_systems()]}
    coastal = systems["Coastal SWRO (Abundant Solar)"]
    highland = systems["Highland Interior (+1500m lift, 600km)"]
    assert coastal["total_usd_per_m3"] < 0.50
    assert highland["total_kwh_per_m3"] > coastal["total_kwh_per_m3"] * 3.5
    assert highland["total_usd_per_m3"] > coastal["total_usd_per_m3"] * 2.5

    with pytest.raises(ValueError):
        compute_water_economics(
            WaterSystemSpec("Impossible", 0.02, SWRO_THERMODYNAMIC_MIN_KWH_PER_M3 - 0.1, 0.0, 0.0)
        )


def test_integrated_scenarios_sensitivity_and_plot_smoke(tmp_path: Path) -> None:
    data = run_all_scenarios()
    by_name = {row["scenario"]: row for row in data["integrated_scenarios"]}
    assert (
        by_name["Fusion_Post_Scarcity"]["basic_basket_per_person_usd_month"]
        < by_name["Abundant_Solar_No_Fusion"]["basic_basket_per_person_usd_month"]
        < by_name["Constrained_Transition"]["basic_basket_per_person_usd_month"]
        < by_name["Baseline_2026"]["basic_basket_per_person_usd_month"]
    )
    # Food supply cost falls monotonically across increasingly abundant scenarios
    assert (
        by_name["Fusion_Post_Scarcity"]["food_usd_per_person_day"]
        < by_name["Abundant_Solar_No_Fusion"]["food_usd_per_person_day"]
        < by_name["Constrained_Transition"]["food_usd_per_person_day"]
        < by_name["Baseline_2026"]["food_usd_per_person_day"]
    )

    # Developing-world 2026 subsistence basket is dramatically below OECD-standard 2026 basket
    dev_ref = data["developing_world_2026_reference"]
    assert 80.0 < dev_ref["basic_basket_per_person_usd_month"] < 200.0
    assert dev_ref["basic_basket_per_person_usd_month"] < by_name["Baseline_2026"]["basic_basket_per_person_usd_month"] * 0.30

    # Developing-world 4-scenario trajectories (both Local Subsistence and Upgraded OECD Standard)
    dev_by_name = {row["scenario"]: row for row in data["developing_integrated_scenarios"]}
    assert dev_by_name["Baseline_2026"]["local_subsistence_basket_usd_month"] == pytest.approx(
        dev_ref["basic_basket_per_person_usd_month"], abs=0.2
    )
    assert (
        dev_by_name["Fusion_Post_Scarcity"]["local_subsistence_basket_usd_month"]
        < dev_by_name["Abundant_Solar_No_Fusion"]["local_subsistence_basket_usd_month"]
        < dev_by_name["Constrained_Transition"]["local_subsistence_basket_usd_month"]
        < dev_by_name["Baseline_2026"]["local_subsistence_basket_usd_month"]
    )
    assert (
        dev_by_name["Fusion_Post_Scarcity"]["upgraded_oecd_standard_basket_usd_month"]
        < dev_by_name["Abundant_Solar_No_Fusion"]["upgraded_oecd_standard_basket_usd_month"]
        < dev_by_name["Constrained_Transition"]["upgraded_oecd_standard_basket_usd_month"]
        < dev_by_name["Baseline_2026"]["upgraded_oecd_standard_basket_usd_month"]
    )
    # Early transition percentage drop is smaller in Developing local subsistence than OECD
    oecd_trans_drop = 1.0 - (
        by_name["Constrained_Transition"]["basic_basket_per_person_usd_month"]
        / by_name["Baseline_2026"]["basic_basket_per_person_usd_month"]
    )
    dev_trans_drop = 1.0 - (
        dev_by_name["Constrained_Transition"]["local_subsistence_basket_usd_month"]
        / dev_by_name["Baseline_2026"]["local_subsistence_basket_usd_month"]
    )
    assert dev_trans_drop < oecd_trans_drop

    bands = compute_sensitivity_bands()
    for metric, vals in bands.items():
        assert vals["optimistic"] < vals["baseline"] < vals["conservative"], metric

    # Smoke test full plotting pipeline into tmp_path
    outputs = generate_all_plots(data, figures_dir=tmp_path / "figs", results_dir=tmp_path / "res")
    assert all(p.exists() and p.stat().st_size > 1000 for p in outputs)
