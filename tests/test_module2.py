"""Comprehensive unit tests for Module 2: CES Euler adding-up, Walras's Law, comparative statics, Gini."""

from __future__ import annotations

import math
from dataclasses import replace
from pathlib import Path

import pytest

from ourfuture.module2.bifurcation import BifurcationSpec, solve_three_sector_equilibrium
from ourfuture.module2.distribution import (
    compute_distribution_outcomes,
    compute_gini,
    default_redistribution_regimes,
    default_wealth_profiles,
)
from ourfuture.module2.plots import generate_module2_plots
from ourfuture.module2.production import (
    FactorPriceShock,
    default_economy_specs,
    solve_nested_ces_equilibrium,
)
from ourfuture.module2.scenarios import default_bifurcation_specs, run_all_module2_scenarios


def test_ces_baseline_normalization_and_euler_identity() -> None:
    for econ in default_economy_specs().values():
        res = solve_nested_ces_equilibrium(econ, FactorPriceShock("base", 1.0, 1.0, 1.0))
        # Exact baseline normalization: Y_M = 1, w_c = 1, w_p = 1, r_T = 1
        assert float(res["real_output_y_m"]) == pytest.approx(1.0, rel=1e-9)
        assert float(res["w_c_real_index"]) == pytest.approx(1.0, rel=1e-9)
        assert float(res["w_p_real_index"]) == pytest.approx(1.0, rel=1e-9)
        assert float(res["r_t_real_index"]) == pytest.approx(1.0, rel=1e-9)
        assert float(res["euler_residual"]) < 1e-11
        # Shares sum to 1.0 identically
        share_sum = (
            float(res["share_human_labor_total"])
            + float(res["share_ai_compute_capex"])
            + float(res["share_robot_capex"])
            + float(res["share_monopoly_rent"])
            + float(res["share_energy_materials"])
            + float(res["share_land_resources"])
        )
        assert share_sum == pytest.approx(1.0, rel=1e-12)


def test_ces_comparative_statics_and_rent_shifting() -> None:
    oecd = default_economy_specs()["OECD"]
    # Lower automation cost expands real output and lowers human labor share when sigma > 1
    s_hi = FactorPriceShock("hi", 0.50, 0.50, 0.80)
    s_lo = FactorPriceShock("lo", 0.03, 0.06, 0.50)
    r_hi = solve_nested_ces_equilibrium(oecd, s_hi)
    r_lo = solve_nested_ces_equilibrium(oecd, s_lo)
    assert r_lo["real_output_y_m"] > r_hi["real_output_y_m"]
    assert r_lo["share_human_labor_total"] < r_hi["share_human_labor_total"]
    assert r_lo["share_land_resources"] > r_hi["share_land_resources"]
    assert r_lo["euler_residual"] < 1e-10

    # Rent-Shifting Theorem: Singleton markup reduces output, raises monopoly share, reduces land share vs Commoditized
    r_comm = solve_nested_ces_equilibrium(oecd, replace(s_lo, mu_c=1.1, mu_p=1.15))
    r_sing = solve_nested_ces_equilibrium(oecd, replace(s_lo, mu_c=10.0, mu_p=3.0))
    assert r_comm["real_output_y_m"] > r_sing["real_output_y_m"]
    assert r_sing["share_monopoly_rent"] > r_comm["share_monopoly_rent"]
    assert r_comm["share_land_resources"] > r_sing["share_land_resources"]

    # Exact perfect-substitute ASI limit (sigma_c = sigma_p = math.inf)
    for econ in default_economy_specs().values():
        e_inf = replace(econ, sigma_c=math.inf, sigma_p=math.inf)
        r_base = solve_nested_ces_equilibrium(e_inf, FactorPriceShock("base", 1.0, 1.0, 1.0))
        assert float(r_base["real_output_y_m"]) == pytest.approx(1.0, rel=1e-9)
        assert float(r_base["euler_residual"]) < 1e-12
        r_shock = solve_nested_ces_equilibrium(e_inf, FactorPriceShock("solar", 0.03, 0.06, 0.50, 1.1, 1.15))
        assert float(r_shock["euler_residual"]) < 1e-12
        assert float(r_shock["w_c_real_index"]) == pytest.approx(0.03 * 1.1, rel=1e-9)
        assert float(r_shock["w_p_real_index"]) == pytest.approx(0.06 * 1.15, rel=1e-9)
        assert float(r_shock["share_human_labor_total"]) < 0.02

    # Higher sigma_c lowers human labor share monotonically (including sigma -> inf)
    r_low_sig = solve_nested_ces_equilibrium(replace(oecd, sigma_c=1.3, sigma_p=1.2), s_lo)
    r_high_sig = solve_nested_ces_equilibrium(replace(oecd, sigma_c=5.0, sigma_p=3.5), s_lo)
    r_inf_sig = solve_nested_ces_equilibrium(replace(oecd, sigma_c=math.inf, sigma_p=math.inf), s_lo)
    assert r_inf_sig["share_human_labor_total"] < r_high_sig["share_human_labor_total"] < r_low_sig["share_human_labor_total"]


def test_three_sector_walras_law_and_chess_economy() -> None:
    oecd = default_economy_specs()["OECD"]
    bif = default_bifurcation_specs()["OECD"]
    # Exact 2026 baseline normalization: Y_M = 1.0, P_P = 1.0, w_H = 1.0, discretionary_price = 1.0
    base_ts = solve_three_sector_equilibrium(oecd, FactorPriceShock("base", 1.0, 1.0, 1.0), bif)
    assert float(base_ts["y_m_material_output"]) == pytest.approx(1.0, rel=1e-6)
    assert float(base_ts["positional_price_index_vs_material"]) == pytest.approx(1.0, rel=1e-6)
    assert float(base_ts["discretionary_price_index_vs_material"]) == pytest.approx(1.0, rel=1e-6)

    shock = FactorPriceShock("solar", 0.03, 0.06, 0.51, mu_c=1.1, mu_p=1.15)
    res = solve_three_sector_equilibrium(oecd, shock, bif)

    assert float(res["walras_residual"]) < 1e-10
    # Positional prices surge relative to material goods when Y_M expands
    assert float(res["positional_price_index_vs_material"]) > 2.0
    # 3-sector GDP shares sum to 1.0 identically
    assert (
        float(res["material_sector_gdp_share"])
        + float(res["chess_economy_gdp_share"])
        + float(res["positional_goods_gdp_share"])
    ) == pytest.approx(1.0, rel=1e-12)
    # Wage arbitrage clears cleanly when cap does not bind
    if not res["chess_cap_binding"]:
        assert abs(float(res["w_h_to_w_m_ratio"]) - 1.0) < 0.05

    # Stronger authenticity preference (higher beta_h) with FIXED baseline_bif raises human share
    # and draws labor OUT of M (non-increasing Y_M — regression test for H1 workforce inflation bug!)
    bif_narrow = BifurcationSpec("narrow", bif.subsistence_m_bar, 0.64, 0.33, 0.03)
    bif_strong = BifurcationSpec("strong", bif.subsistence_m_bar, 0.50, 0.25, 0.25)
    r_n = solve_three_sector_equilibrium(oecd, shock, bif_narrow, baseline_bif=bif)
    r_s = solve_three_sector_equilibrium(oecd, shock, bif_strong, baseline_bif=bif)
    assert r_s["total_human_labor_share_gdp"] > r_n["total_human_labor_share_gdp"]
    assert r_s["y_m_material_output"] <= r_n["y_m_material_output"] + 1e-6
    assert r_s["w_h_approx_usd_hr"] > r_n["w_h_approx_usd_hr"]


def test_gini_bounds_and_redistribution_monotonicity() -> None:
    assert compute_gini((0.5, 0.5), [0.5, 0.5]) == pytest.approx(0.0, abs=1e-12)
    assert compute_gini((0.99, 0.01), [0.0, 1.0]) == pytest.approx(0.99, rel=1e-6)

    oecd = default_economy_specs()["OECD"]
    bif = default_bifurcation_specs()["OECD"]
    prof = default_wealth_profiles()["OECD"]
    redists = {r.name: r for r in default_redistribution_regimes()}

    ts_2026 = solve_three_sector_equilibrium(oecd, FactorPriceShock("base", 1.0, 1.0, 1.0), bif)
    base_gdp_m = float(ts_2026["total_gdp_in_material_units"])

    # Verify exact 2026 GDP normalization (zero double counting)
    d_2026 = compute_distribution_outcomes(ts_2026, prof, redists["Laissez_Faire"], base_gdp_m)
    assert d_2026["total_gdp_per_capita_material_usd"] == pytest.approx(prof.baseline_gdp_per_capita_usd, rel=1e-9)

    ts_solar = solve_three_sector_equilibrium(oecd, FactorPriceShock("solar", 0.03, 0.06, 0.51, 2.5, 1.5), bif)
    d_lf = compute_distribution_outcomes(ts_solar, prof, redists["Laissez_Faire"], base_gdp_m)
    d_ubi = compute_distribution_outcomes(ts_solar, prof, redists["Tax_Funded_UBI"], base_gdp_m)
    d_ube = compute_distribution_outcomes(ts_solar, prof, redists["Universal_Basic_Equity_UBE"], base_gdp_m)

    assert d_lf["gini"] > d_2026["gini"]
    assert d_ubi["gini"] < d_lf["gini"]
    assert d_ube["gini"] < d_lf["gini"]
    assert d_ube["bottom_50_real_material_usd_yr"] > d_lf["bottom_50_real_material_usd_yr"]

    # Vertical buyout transfers after-tax capital/land residuals to frontier equity with zero GDP leakage
    d_buyout = compute_distribution_outcomes(
        ts_solar, prof, redists["Laissez_Faire"], base_gdp_m, capital_absorption_share=0.75, land_absorption_share=0.45
    )
    assert d_buyout["total_gdp_per_capita_material_usd"] == pytest.approx(
        d_lf["total_gdp_per_capita_material_usd"], rel=1e-12
    )
    assert d_buyout["gini"] > d_lf["gini"]
    assert d_buyout["top_1_income_share"] > d_lf["top_1_income_share"]

    # Buyout under Tax_Funded_UBI / UBE keeps factor-level tax base invariant (no spurious tax windfall)
    d_buyout_ubi = compute_distribution_outcomes(
        ts_solar, prof, redists["Tax_Funded_UBI"], base_gdp_m, capital_absorption_share=0.75, land_absorption_share=0.45
    )
    assert d_buyout_ubi["public_dividend_per_capita_usd_yr"] == pytest.approx(
        d_ubi["public_dividend_per_capita_usd_yr"], rel=1e-12
    )
    assert d_buyout_ubi["gini"] > d_ubi["gini"]

    with pytest.raises(ValueError):
        compute_distribution_outcomes(ts_solar, prof, redists["Laissez_Faire"], base_gdp_m, capital_absorption_share=1.2)


def test_full_module2_scenarios_and_plots_smoke(tmp_path: Path) -> None:
    data = run_all_module2_scenarios()
    assert len(data["regime_progression_material_ces"]) == 8
    assert len(data["sigma_sensitivity_abundant_solar"]) == 14
    assert len(data["market_structure_comparison"]) == 10
    assert len(data["market_structure_sigma_grid"]) == 70
    assert len(data["distribution_matrix"]) > 30

    # Material share decomposition sums identically to 1.0 across all 70 market-sigma grid rows
    for row in data["market_structure_sigma_grid"]:
        total_share = (
            row["share_frontier_balance_sheet"]
            + row["share_external_land"]
            + row["share_external_cap_energy"]
            + row["share_human_labor_total"]
        )
        assert total_share == pytest.approx(1.0, rel=1e-12)

    oecd_mc = {r["market_structure"]: r for r in data["market_structure_comparison"] if r["economy"] == "OECD"}
    assert oecd_mc["Singleton_Vertical_Buyout"]["real_output_y_m"] > oecd_mc["Singleton_Monopoly"]["real_output_y_m"] * 1.8
    assert (
        oecd_mc["Singleton_Vertical_Buyout"]["share_frontier_balance_sheet"]
        > oecd_mc["Oligopoly_Vertical_Conglomerates"]["share_frontier_balance_sheet"]
        > oecd_mc["Commoditized_Multipolar"]["share_frontier_balance_sheet"]
    )
    assert (
        oecd_mc["Singleton_Vertical_Buyout"]["laissez_faire_gini"]
        > oecd_mc["Oligopoly_Vertical_Conglomerates"]["laissez_faire_gini"]
        > oecd_mc["Commoditized_Multipolar"]["laissez_faire_gini"]
    )
    # Under UBE, Commoditized beats Buyout Singleton on both Gini and Bottom 50% material welfare
    assert oecd_mc["Commoditized_Multipolar"]["ube_35pct_gini"] < oecd_mc["Singleton_Vertical_Buyout"]["ube_35pct_gini"]
    assert (
        oecd_mc["Commoditized_Multipolar"]["ube_35pct_b50_material_usd_yr"]
        > oecd_mc["Singleton_Vertical_Buyout"]["ube_35pct_b50_material_usd_yr"]
    )

    # Exact parity between market_structure_comparison and distribution_matrix
    dist_oecd_buyout_lf = next(
        r
        for r in data["distribution_matrix"]
        if r["economy"] == "OECD"
        and r["shock"] == "Abundant_Solar_No_Fusion"
        and r["market_structure"] == "Singleton_Vertical_Buyout"
        and r["redistribution"] == "Laissez_Faire"
    )
    assert oecd_mc["Singleton_Vertical_Buyout"]["laissez_faire_gini"] == pytest.approx(
        dist_oecd_buyout_lf["gini"], rel=1e-12
    )

    outputs = generate_module2_plots(data, figures_dir=tmp_path / "figs", results_dir=tmp_path / "res")
    assert all(p.exists() and p.stat().st_size > 1000 for p in outputs)
