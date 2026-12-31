"""Unit tests for Module 4: Game Theory, Social Contracts & Geopolitics."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest

from ourfuture.module4.domestic_bargaining import (
    default_domestic_params,
    solve_domestic_bargaining_spe,
    sweep_domestic_phase_diagram,
)
from ourfuture.module4.geopolitics import (
    default_global_blocs,
    solve_geopolitical_regimes,
    solve_superpower_diffusion_game,
)
from ourfuture.module4.plots import generate_all_module4_plots
from ourfuture.module4.scenarios import export_module4_outputs, run_all_module4_scenarios
from ourfuture.module4.state_capture import solve_lab_state_game, sweep_race_pressure_curve


def test_domestic_bargaining_spe_and_phase_boundaries() -> None:
    for econ in ("OECD", "Developing"):
        base = default_domestic_params(econ)

        # High institutional commitment -> Pre-Committed Constitutional UBE
        ube = solve_domestic_bargaining_spe(replace(base, institutional_commitment_kappa=0.30, autonomous_security_cost_csec=0.10))
        assert ube["spe_no_deviation_verified"] is True
        assert ube["equilibrium_regime"] == "Pre_Committed_UBE"

        # Moderate commitment -> Fragile Annual Tax-UBI
        ubi = solve_domestic_bargaining_spe(replace(base, institutional_commitment_kappa=0.20, autonomous_security_cost_csec=0.10))
        assert ubi["spe_no_deviation_verified"] is True
        assert ubi["equilibrium_regime"] == "Fragile_Annual_UBI"

        # Weak commitment + non-trivial coercion cost -> Bread-and-Circuses Patronage
        pat = solve_domestic_bargaining_spe(replace(base, institutional_commitment_kappa=0.06, autonomous_security_cost_csec=0.10))
        assert pat["spe_no_deviation_verified"] is True
        assert pat["equilibrium_regime"] == "Bread_and_Circuses_Patronage"

        # Weak commitment + ultra-cheap autonomous security -> Neo-Feudal Coercion
        coe = solve_domestic_bargaining_spe(replace(base, institutional_commitment_kappa=0.04, autonomous_security_cost_csec=0.025))
        assert coe["spe_no_deviation_verified"] is True
        assert coe["equilibrium_regime"] == "Neo_Feudal_Coercion"

        # Strict welfare ordering across contracts & exact no-double-count Stone-Geary check
        assert ube["citizen_p2_material_baskets"] > ubi["citizen_p2_material_baskets"] > pat["citizen_p2_material_baskets"] > coe["citizen_p2_material_baskets"]
        assert ube["citizen_p2_composite_baskets"] < ube["citizen_p2_material_baskets"]
        if econ == "OECD":
            assert ube["citizen_p2_material_baskets"] == pytest.approx(15.98, abs=0.05)
            assert coe["citizen_p2_material_baskets"] < 1.0  # Coercion drops below basic physical floor!

        # Independent Period-1 unilateral-deviation check on canonical SPEs
        for res in (ube, ubi, pat, coe):
            max_e = max(float(b["elite_total_payoff"]) for b in res["all_p1_branches"])
            assert float(res["elite_total_payoff"]) >= max_e - 1e-4

        # All four canonical regimes present in 2D phase diagram
        pd = sweep_domestic_phase_diagram(econ)
        for req in ("Pre_Committed_UBE", "Fragile_Annual_UBI", "Bread_and_Circuses_Patronage", "Neo_Feudal_Coercion"):
            assert pd["regime_counts"].get(req, 0) > 0


def test_lab_vs_state_nash_equilibrium_and_race_tipping() -> None:
    low = solve_lab_state_game(0.15, rule_of_law=0.70, allow_velocity_equity=False)
    high = solve_lab_state_game(0.88, rule_of_law=0.70, allow_velocity_equity=False)
    high_eq = solve_lab_state_game(0.88, rule_of_law=0.70, allow_velocity_equity=True)

    assert low["outcome_label"] == "Cooperative_Constitutional_UBE"
    assert high["outcome_label"] == "State_Fused_National_Champion_Singleton"
    assert high_eq["outcome_label"] == "Cooperative_Constitutional_UBE"
    assert high_eq["state_payoff"] > high["state_payoff"]

    # Verify exact Nash best-response property on every reported pure NE across entire sweep
    sweep = sweep_race_pressure_curve(rule_of_law=0.70)
    assert sweep["tipping_rho_baseline"] is not None
    assert 0.25 <= sweep["tipping_rho_baseline"] <= 0.75
    assert sweep["tipping_rho_velocity_equity"] is None  # Velocity equity prevents capture across entire [0, 1]
    for pt in sweep["baseline_curve"] + sweep["velocity_equity_curve"]:
        pmat = pt["payoff_matrix"]
        l_strats = sorted({k.split("__")[0] for k in pmat})
        s_strats = sorted({k.split("__")[1] for k in pmat})
        for ne in pt["pure_nash_equilibria"]:
            ls, ss = ne["lab_strategy"], ne["state_strategy"]
            u_l = pmat[f"{ls}__{ss}"]["lab"]
            u_s = pmat[f"{ls}__{ss}"]["state"]
            assert all(u_l >= pmat[f"{la}__{ss}"]["lab"] - 1e-9 for la in l_strats)
            assert all(u_s >= pmat[f"{ls}__{sa}"]["state"] - 1e-9 for sa in s_strats)


def test_geopolitics_3bloc_conservation_and_superpower_ne() -> None:
    blocs = default_global_blocs()
    assert sum(b.pop_billions for b in blocs) == pytest.approx(8.20, rel=1e-9)
    assert sum(b.compute_control_share for b in blocs) == pytest.approx(1.0, rel=1e-9)
    assert sum(b.critical_mineral_share for b in blocs) == pytest.approx(1.0, rel=1e-9)

    regs = {r["regime"]: r for r in solve_geopolitical_regimes(blocs)}
    assert set(regs.keys()) == {
        "Open_Commodity_Diffusion",
        "Bipolar_Tech_Bloc_Competition",
        "Mercantilist_Export_Controls",
    }
    # Open diffusion maximizes world welfare and Labor-Abundant welfare; Bipolar cushions vs. Mercantilist cartel
    assert regs["Open_Commodity_Diffusion"]["world_avg_oecd_baskets"] > regs["Bipolar_Tech_Bloc_Competition"]["world_avg_oecd_baskets"]
    assert regs["Bipolar_Tech_Bloc_Competition"]["world_avg_oecd_baskets"] > regs["Mercantilist_Export_Controls"]["world_avg_oecd_baskets"]
    assert regs["Open_Commodity_Diffusion"]["labor_abundant_oecd_baskets"] > regs["Bipolar_Tech_Bloc_Competition"]["labor_abundant_oecd_baskets"]
    assert regs["Bipolar_Tech_Bloc_Competition"]["labor_abundant_oecd_baskets"] > regs["Mercantilist_Export_Controls"]["labor_abundant_oecd_baskets"]
    # Mercantilist cartel creates highest global gap & highest Labor-Abundant instability
    assert regs["Mercantilist_Export_Controls"]["frontier_to_labor_welfare_ratio"] > regs["Open_Commodity_Diffusion"]["frontier_to_labor_welfare_ratio"] * 2.0
    assert regs["Mercantilist_Export_Controls"]["labor_abundant_instability"] > regs["Open_Commodity_Diffusion"]["labor_abundant_instability"] + 0.4

    # 2-Superpower game unique NE is Bipolar Tech-Bloc Competition (verify strict dominance!)
    sg = solve_superpower_diffusion_game()
    assert len(sg["pure_nash_equilibria"]) == 1
    assert sg["pure_nash_equilibria"][0]["power_a"] == "Subsidize_Ally_Bloc"
    assert sg["pure_nash_equilibria"][0]["power_b"] == "Subsidize_Ally_Bloc"
    spmat = sg["payoff_matrix"]
    for sb in sg["strategies"]:
        u_sub = spmat[f"Subsidize_Ally_Bloc__{sb}"]["power_a"]
        assert u_sub > spmat[f"Open_Export__{sb}"]["power_a"]
        assert u_sub > spmat[f"Restrict_Cartel__{sb}"]["power_a"]


def test_full_module4_scenarios_and_plots_smoke(tmp_path: Path) -> None:
    res = run_all_module4_scenarios()
    json_path, csv_path = export_module4_outputs(res, tmp_path / "results")
    plot_paths = generate_all_module4_plots(res, tmp_path / "figs", tmp_path / "results")

    assert json_path.exists()
    assert csv_path.exists()
    loaded = json.loads(json_path.read_text(encoding="utf-8"))
    assert loaded["version"] == "1.0"
    for p in plot_paths:
        assert p.exists()
        assert p.stat().st_size > 10_000
