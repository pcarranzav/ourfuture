"""Unit tests and physical sanity checks for Module 1."""

from __future__ import annotations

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
    default_energy_sources,
    max_power_tw_for_warming,
    waste_heat_warming_k,
)
from ourfuture.module1.food import compute_food_economics, default_food_systems
from ourfuture.module1.robotics import (
    ROBOT_RAW_MATERIAL_COST_USD,
    RobotRegimeSpec,
    compute_mineral_bottlenecks,
    compute_robot_hourly_cost,
    default_robot_regimes,
    simulate_fleet_buildout,
)
from ourfuture.module1.scenarios import run_all_scenarios
from ourfuture.module1.shelter import compute_shelter_economics, default_shelter_archetypes


def test_crf_zero_rate_and_positive_rate() -> None:
    assert capital_recovery_factor(0.0, 20.0) == pytest.approx(0.05)
    assert capital_recovery_factor(0.05, 20.0) > 0.05


def test_energy_lcoe_and_waste_heat_roundtrip() -> None:
    sources = [compute_lcoe(s) for s in default_energy_sources()]
    # All sources have positive CapEx-dominated costs (fusion is not literally $0)
    for src in sources:
        assert float(src["total_usd_per_kwh"]) > 0.005
        assert float(src["capex_usd_per_kwh"]) > 0.0

    # Roundtrip waste heat warming <-> max TW
    tw_1k = max_power_tw_for_warming(1.0)
    assert waste_heat_warming_k(tw_1k) == pytest.approx(1.0, rel=1e-6)
    assert tw_1k > 20.0 * CURRENT_GLOBAL_PRIMARY_POWER_TW


def test_compute_respects_landauer_and_monotonic_energy() -> None:
    regimes = [compute_inference_economics(c) for c in default_compute_regimes()]
    for r in regimes:
        assert float(r["j_per_bit_op"]) > LANDAUER_J_PER_BIT_300K
        assert float(r["landauer_multiple_300k"]) > 1e5

    low_e = ComputeRegimeSpec("low", 0.01, 1.1, 0.1, 10.0, 4.0, 0.05, 0.8, 0.1)
    high_e = ComputeRegimeSpec("high", 0.10, 1.1, 0.1, 10.0, 4.0, 0.05, 0.8, 0.1)
    assert (
        compute_inference_economics(low_e)["total_usd_per_1m_tokens"]
        < compute_inference_economics(high_e)["total_usd_per_1m_tokens"]
    )


def test_robotics_cost_and_buildout_monotonicity() -> None:
    regimes = [compute_robot_hourly_cost(r) for r in default_robot_regimes()]
    # Mature self-mfg robot should be dramatically cheaper than 2026 early humanoid
    assert regimes[-1]["usd_per_human_equiv_hr"] < regimes[0]["usd_per_human_equiv_hr"] * 0.05
    assert regimes[-1]["usd_per_human_equiv_hr"] < 0.50
    assert sum(ROBOT_RAW_MATERIAL_COST_USD.values()) > 500.0

    fast = simulate_fleet_buildout(doubling_time_years=1.0)
    slow = simulate_fleet_buildout(doubling_time_years=2.5)
    assert fast[-1]["active_fleet"] > slow[-1]["active_fleet"]

    # NdPr rare earths should flag as a significant bottleneck (>100% of current supply)
    minerals = {m["mineral"]: m for m in compute_mineral_bottlenecks(200_000_000.0)}
    assert minerals["NdPr Rare Earths"]["pct_of_current_global_supply"] > 100.0


def test_food_photosynthesis_limit_and_paradigm_shift() -> None:
    systems = {f["name"]: f for f in [compute_food_economics(s) for s in default_food_systems()]}
    modern = systems["Modern High-Yield Corn (12 t/ha)"]["people_fed_per_ha"]
    c4_ceiling = systems["C4 Photosynthesis Ceiling (Speed of Light)"]["people_fed_per_ha"]
    solar_ferm = systems["Solar PV + Electro-Fermentation (Mature)"]["people_fed_per_ha"]

    # C4 theoretical ceiling is roughly 4-6x current commercial corn (~2-3x world-record yields)
    assert 3.0 < (c4_ceiling / modern) < 7.0
    # Solar PV + electro-fermentation exceeds open-field C4 ceiling per hectare (year-round capture!)
    assert solar_ferm > 3.0 * c4_ceiling


def test_shelter_positional_land_dominates_prime_urban() -> None:
    archetypes = {s["name"]: s for s in [compute_shelter_economics(a) for a in default_shelter_archetypes()]}
    prime_2026 = archetypes["Prime Urban Core (2026)"]
    prime_robot = archetypes["Prime Urban Core (Robotic)"]
    rural_robot = archetypes["Rural / Abundant Land (Robotic)"]

    # Robotic construction slashes rural housing, but prime urban remains land-dominated
    assert prime_robot["positional_land_share_pct"] > 90.0
    assert rural_robot["total_upfront_usd"] < 100_000.0
    assert prime_robot["total_upfront_usd"] > 0.75 * prime_2026["total_upfront_usd"]


def test_integrated_scenarios_order() -> None:
    data = run_all_scenarios()
    by_name = {row["scenario"]: row for row in data["integrated_scenarios"]}
    assert (
        by_name["Fusion_Post_Scarcity"]["basic_material_basket_usd_month"]
        < by_name["Abundant_Solar_No_Fusion"]["basic_material_basket_usd_month"]
        < by_name["Baseline_2026"]["basic_material_basket_usd_month"]
    )
