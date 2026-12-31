"""Comprehensive unit tests for Module 3: trajectories, labor/fiscal transition, Fisher debt, Leslie demographics."""

from __future__ import annotations

from pathlib import Path

import pytest

from ourfuture.module3.debt_assets import default_monetary_regimes, simulate_debt_and_asset_repricing
from ourfuture.module3.demographics import (
    ASFR_WEIGHTS,
    N_COHORTS,
    _five_year_survival_probs,
    _implied_life_expectancy,
    _initial_cohort_vector,
    _step_leslie,
    default_demographic_regimes,
    default_region_inits,
    simulate_demographic_regime,
)
from ourfuture.module3.labor_transition import simulate_labor_and_fiscal_transition
from ourfuture.module3.plots import generate_module3_plots
from ourfuture.module3.scenarios import run_all_module3_scenarios
from ourfuture.module3.trajectories import build_annual_trajectory, default_transition_paths


def test_trajectories_monotonicity_and_2026_identity() -> None:
    for path in default_transition_paths():
        for econ in ("OECD", "Developing"):
            traj = build_annual_trajectory(path, econ)
            assert len(traj) == 31
            assert traj[0]["year"] == 2026
            assert traj[-1]["year"] == 2056
            # Exact 2026 baseline calibration
            assert traj[0]["p_c_phys"] == pytest.approx(1.0)
            assert traj[0]["p_p_phys"] == pytest.approx(1.0)
            assert traj[0]["p_e"] == pytest.approx(1.0)
            assert traj[0]["mu_c"] == pytest.approx(1.0)
            # Monotonic adoption progress & non-increasing physical price indices
            for i in range(len(traj) - 1):
                assert traj[i + 1]["cog_adoption_pct"] >= traj[i]["cog_adoption_pct"] - 1e-6
                assert traj[i + 1]["phys_robot_saturation_pct"] >= traj[i]["phys_robot_saturation_pct"] - 1e-6
                assert traj[i + 1]["p_c_phys"] <= traj[i]["p_c_phys"] + 1e-9
                assert traj[i + 1]["p_p_phys"] <= traj[i]["p_p_phys"] + 1e-9


def test_labor_and_fiscal_transition_mechanics() -> None:
    paths = {p.name: p for p in default_transition_paths()}
    fast = simulate_labor_and_fiscal_transition(paths["Fast_ASI_Fast_Robots"], "OECD")
    base = simulate_labor_and_fiscal_transition(paths["Baseline_Messy_Middle"], "OECD")
    slow = simulate_labor_and_fiscal_transition(paths["Slow_Constrained_Rollout"], "OECD")

    # Faster automation creates a sharper peak unemployment hump than slow rollout
    assert fast["summary"]["peak_unemployment_pct"] > slow["summary"]["peak_unemployment_pct"]
    # Cognitive wave peaks before physical wave in Baseline_Messy_Middle
    assert base["summary"]["peak_cog_hump_year"] < base["summary"]["peak_phys_hump_year"]
    # Legacy payroll-tax revenue erodes substantially as labor share falls
    assert base["summary"]["min_legacy_tax_rev_pct_gdp"] < base["summary"]["tax_rev_2026_pct_gdp"] - 5.0
    # Proactive capital-tax reform moves budget into surplus by 2045 (both full-absorption & capped post-work)
    assert base["summary"]["reformed_balance_2045_pct_gdp"] > 0.0
    assert base["summary"]["capped_reformed_balance_2045_pct_gdp"] > 0.0

    # Under Capped Superstar / Post-Work mode, traditional Material employment collapses permanently
    # and 2056 structural non-employment stays far above the frictional tail
    assert base["summary"]["material_employed_2056_pct"] < 25.0
    assert base["summary"]["post_work_2056_pct"] > 50.0
    assert base["summary"]["post_work_2056_pct"] > base["annual"][-1]["unemployment_total_pct"] + 30.0
    assert base["summary"]["peak_capped_legacy_deficit_pct_gdp"] >= base["summary"]["peak_legacy_deficit_pct_gdp"]

    # Unemployment always bounded in [0, 65%] (and post-work in [0, 90%]) with exact 100% capped conservation
    for row in base["annual"]:
        assert 0.0 <= float(row["unemployment_total_pct"]) <= 65.0
        assert 0.0 <= float(row["post_work_non_employed_pct"]) <= 90.0
        assert 0.0 <= float(row["material_employed_pct"]) <= 100.0
        assert (
            float(row["material_employed_pct"])
            + float(row["chess_employed_capped_pct"])
            + float(row["post_work_non_employed_pct"])
        ) == pytest.approx(100.0, abs=0.05)
        expected_def = (
            float(row["public_core_spend_pct_gdp"])
            + float(row["transfer_spend_pct_gdp"])
            - float(row["legacy_tax_rev_pct_gdp"])
        )
        assert float(row["legacy_fiscal_deficit_pct_gdp"]) == pytest.approx(expected_def, abs=0.03)


def test_fisher_debt_deflation_and_monetary_regimes() -> None:
    base_path = next(p for p in default_transition_paths() if p.name == "Baseline_Messy_Middle")
    trans = simulate_labor_and_fiscal_transition(base_path, "OECD")["annual"]
    mregs = {m.name: m for m in default_monetary_regimes()}

    cpi = simulate_debt_and_asset_repricing(trans, mregs["CPI_2pct_Target"])
    ngdp = simulate_debt_and_asset_repricing(trans, mregs["NGDP_5pct_Target"])
    defl = simulate_debt_and_asset_repricing(trans, mregs["Fixed_Money_Deflation"])

    # Exact Fisher real-debt identity at 2026 and post-2026
    assert defl["annual"][0]["p_m_nominal_index"] == pytest.approx(1.0)
    assert defl["annual"][0]["rural_mortgage_ltv_pct"] == pytest.approx(80.0, abs=0.1)
    for row in defl["annual"]:
        assert float(row["real_debt_burden_multiplier"]) == pytest.approx(
            1.0 / float(row["p_m_nominal_index"]), rel=1e-2
        )
    # 4th archetype (Renting Knowledge Worker wage index) tracked cleanly
    assert cpi["annual"][0]["renting_worker_wage_idx"] == pytest.approx(1.0)
    assert cpi["summary"]["renting_worker_wage_2050_idx"] < 1.0

    # Fixed money deflation drives rural LTV severely underwater (>100%), far worse than CPI targeting
    assert defl["summary"]["peak_rural_ltv_pct"] > 120.0
    assert defl["summary"]["peak_rural_ltv_pct"] > ngdp["summary"]["peak_rural_ltv_pct"]
    assert defl["summary"]["peak_rural_ltv_pct"] > cpi["summary"]["peak_rural_ltv_pct"]
    # Prime urban homeowner net equity grows massively even while rural structure deflates
    assert cpi["summary"]["prime_equity_2050_multiple"] > 10.0


def test_leslie_cohort_conservation_and_demographic_attractors() -> None:
    assert sum(ASFR_WEIGHTS) == pytest.approx(1.0, rel=1e-12)
    regs = default_region_inits()
    assert sum(r.pop_2026_billions for r in regs) == pytest.approx(8.20, rel=1e-9)

    # Gompertz mortality bisection hits UN WPP 2024 period life expectancy within 0.05 yr
    for reg in regs:
        surv_r = _five_year_survival_probs(reg.base_life_exp_years, 0.0)
        assert _implied_life_expectancy(surv_r) == pytest.approx(reg.base_life_exp_years, abs=0.05)

    # Exact Leslie step conservation: next_pop == survived_existing + survived_births (with 1.0x infant survival)
    init_v = _initial_cohort_vector(regs[0])
    assert len(init_v) == N_COHORTS
    assert sum(init_v) == pytest.approx(regs[0].pop_2026_billions, rel=1e-12)
    surv = _five_year_survival_probs(regs[0].base_life_exp_years, 0.0)
    nxt, births = _step_leslie(init_v, 2.1, surv)
    expected_existing_surv = init_v[0] * (surv[0] ** 0.5) + sum(init_v[i] * surv[i] for i in range(1, N_COHORTS))
    expected_births_surv = births * (surv[0] ** 0.5)
    assert sum(nxt) == pytest.approx(expected_existing_surv + expected_births_surv, rel=1e-12)
    assert all(v >= 0.0 for v in nxt)

    # Compare all 4 demographic regimes
    dregs = {r.name: r for r in default_demographic_regimes()}
    anti = simulate_demographic_regime(dregs["Baseline_AntiNatalist"])
    pro = simulate_demographic_regime(dregs["Abundance_Pronatalist"])
    lev = simulate_demographic_regime(dregs["Radical_Longevity_LEV"])
    cult = simulate_demographic_regime(dregs["Cultural_Selection_TwoGroup"])

    # Exact 2026 initial TFR identity across all 4 regimes (zero year-0 discontinuity)
    tfr0 = anti["timeline"][0]["world_effective_tfr"]
    assert pro["timeline"][0]["world_effective_tfr"] == pytest.approx(tfr0, abs=0.02)
    assert lev["timeline"][0]["world_effective_tfr"] == pytest.approx(tfr0, abs=0.02)
    assert cult["timeline"][0]["world_effective_tfr"] == pytest.approx(tfr0, abs=0.02)

    assert pro["summary"]["world_pop_2101_b"] > anti["summary"]["world_pop_2101_b"] + 2.0
    assert lev["summary"]["world_pop_2101_b"] > anti["summary"]["world_pop_2101_b"] + 1.5
    assert lev["summary"]["world_median_age_2101"] > pro["summary"]["world_median_age_2101"] + 15.0
    # Cultural selection high-TFR subgroup expands significantly from 15% starting share
    assert cult["summary"]["high_tfr_share_2101_pct"] > 30.0
    assert cult["summary"]["world_pop_2101_b"] > anti["summary"]["world_pop_2101_b"]


def test_full_module3_scenarios_and_plots_smoke(tmp_path: Path) -> None:
    data = run_all_module3_scenarios()
    assert len(data["transitions"]) == 6
    assert len(data["debt_repricing"]) == 6
    assert len(data["demographics"]) == 4
    outputs = generate_module3_plots(data, figures_dir=tmp_path / "figs", results_dir=tmp_path / "res")
    assert all(p.exists() and p.stat().st_size > 1000 for p in outputs)
