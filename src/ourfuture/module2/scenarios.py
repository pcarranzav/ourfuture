"""Integrated Module 2 scenarios linking Module 1 physical floors to macro & distribution outcomes.

Runs both OECD and Developing economies across:
1. Module 1 physical regimes (2026 Baseline -> Constrained Transition -> Abundant Solar -> Fusion)
2. Substitution elasticity (sigma) sensitivity sweeps
3. Market structure regimes (Commoditized vs. Oligopoly vs. Singleton)
4. Chess Economy preference sweeps (Narrow 3% -> Baseline 10% -> Strong Authenticity 22%)
5. Redistribution regimes (Laissez-Faire, Patronage, Tax-Funded UBI, Universal Basic Equity)
"""

from __future__ import annotations

from dataclasses import asdict, replace

from ourfuture.module1.scenarios import run_all_scenarios as run_module1_scenarios

from .bifurcation import BifurcationSpec, calibrate_subsistence_m_bar, solve_three_sector_equilibrium
from .distribution import (
    compute_distribution_outcomes,
    default_redistribution_regimes,
    default_wealth_profiles,
)
from .market_structure import MarketStructureSpec, default_market_structures
from .production import (
    EconomyProductionSpec,
    FactorPriceShock,
    default_economy_specs,
    solve_nested_ces_equilibrium,
)


def build_module1_factor_shocks(m1_data: dict) -> dict[str, dict[str, FactorPriceShock]]:
    """Map Module 1 physical cost floors into effective CES price indices for OECD & Developing.

    In 2026 Baseline, all effective indices = 1.0 (calibrated baseline shares).
    In future regimes, effective automation indices combine Module 1's physical cost ratio
    with decaying integration/deployment overhead, scaled by regional baseline wages
    ($55/$28 OECD vs. $10/$4 Developing) so developing physical automation lags realistically.
    """
    m1_by_name = {row["scenario"]: row for row in m1_data["integrated_scenarios"]}
    e_2026 = float(m1_by_name["Baseline_2026"]["energy_usd_per_kwh"])
    r_2026 = float(m1_by_name["Baseline_2026"]["robot_usd_per_human_hr"])
    c_2026 = float(m1_by_name["Baseline_2026"]["cognitive_heavy_agentic_usd_hr"])

    # Integration/reliability overhead floors (as fraction of 2026 effective replacement cost)
    # reflecting that full task-level autonomy takes years even after raw tokens become cheap.
    ai_integration = {
        "Baseline_2026": 1.0,
        "Constrained_Transition": 0.14,
        "Abundant_Solar_No_Fusion": 0.025,
        "Fusion_Post_Scarcity": 0.008,
    }
    robot_integration = {
        "Baseline_2026": 1.0,
        "Constrained_Transition": 0.08,
        "Abundant_Solar_No_Fusion": 0.025,
        "Fusion_Post_Scarcity": 0.010,
    }

    shocks: dict[str, dict[str, FactorPriceShock]] = {"OECD": {}, "Developing": {}}
    for scen_name in [
        "Baseline_2026",
        "Constrained_Transition",
        "Abundant_Solar_No_Fusion",
        "Fusion_Post_Scarcity",
    ]:
        row = m1_by_name[scen_name]
        p_e = float(row["energy_usd_per_kwh"]) / e_2026

        if scen_name == "Baseline_2026":
            shocks["OECD"][scen_name] = FactorPriceShock(scen_name, 1.0, 1.0, 1.0)
            shocks["Developing"][scen_name] = FactorPriceShock(scen_name, 1.0, 1.0, 1.0)
            continue

        # OECD effective automation indices (physical floor + integration overhead)
        c_ratio = float(row["cognitive_heavy_agentic_usd_hr"]) / c_2026
        r_ratio = float(row["robot_usd_per_human_hr"]) / r_2026

        p_c_oecd = min(1.0, 0.25 * c_ratio + ai_integration[scen_name])
        p_p_oecd = min(1.0, 0.85 * r_ratio + robot_integration[scen_name])

        # Developing economy faces higher relative automation cost during transition because
        # local wages ($10/$4) are much lower relative to global hardware/robots, before
        # converging as robot costs fall below $1/hr and open-weight AI diffuses.
        p_c_dev = min(1.0, p_c_oecd * 1.45)
        p_p_dev = min(1.0, max(r_ratio * 2.2, p_p_oecd * 2.5))

        shocks["OECD"][scen_name] = FactorPriceShock(scen_name, p_c_oecd, p_p_oecd, p_e)
        shocks["Developing"][scen_name] = FactorPriceShock(scen_name, p_c_dev, p_p_dev, max(0.30, p_e * 1.05))

    return shocks


def default_bifurcation_specs() -> dict[str, BifurcationSpec]:
    """Baseline Stone-Geary preferences with exact M-unit subsistence calibrated to Module 1."""
    oecd_sub_share = (706.8 * 12.0) / 60_000.0  # 14.14% of 2026 OECD 3-sector GDP
    dev_sub_share = (153.0 * 12.0) / 8_500.0  # 21.60% of 2026 Developing 3-sector GDP
    return {
        "OECD": BifurcationSpec(
            name="Baseline_Chess_12pct",
            subsistence_m_bar=calibrate_subsistence_m_bar(oecd_sub_share, beta_m=0.58),
            beta_m=0.58,
            beta_p=0.30,  # Prime urban housing, status, unique land/assets
            beta_h=0.12,  # Human authenticity / chess economy (live sports, art, care, governance)
        ),
        "Developing": BifurcationSpec(
            name="Baseline_Chess_10pct",
            subsistence_m_bar=calibrate_subsistence_m_bar(dev_sub_share, beta_m=0.66),
            beta_m=0.66,  # Higher marginal share on upgrading material living standards
            beta_p=0.24,
            beta_h=0.10,
        ),
    }


def run_all_module2_scenarios() -> dict:
    """Execute all Module 2 models and return a complete serializable dictionary."""
    m1_data = run_module1_scenarios()
    econs = default_economy_specs()
    shocks = build_module1_factor_shocks(m1_data)
    markets = default_market_structures()
    bifs = default_bifurcation_specs()
    profiles = default_wealth_profiles()
    redists = default_redistribution_regimes()

    # 1. Core factor-share & wage progression across Module 1 regimes (under Oligopoly baseline vs Commoditized)
    oligopoly = markets[1]  # Oligopoly_Frontier_Labs (mu_c=2.5, mu_p=1.5)
    commoditized = markets[0]  # Commoditized_Multipolar (mu_c=1.1, mu_p=1.15)
    regime_progression: list[dict] = []
    for econ_name, econ in econs.items():
        for scen_name, base_shock in shocks[econ_name].items():
            # At 2026 baseline markups = 1.0 (calibrated reference); in post-2026 regimes apply Commoditized
            if scen_name == "Baseline_2026":
                s = base_shock
            else:
                s = replace(base_shock, mu_c=commoditized.mu_c, mu_p=commoditized.mu_p)
            res = solve_nested_ces_equilibrium(econ, s)
            regime_progression.append(res)

    # 2. Elasticity of substitution (sigma) sensitivity sweep on Abundant_Solar_No_Fusion (OECD & Developing)
    sigma_sweep: list[dict] = []
    for econ_name, econ in econs.items():
        base_shock = replace(
            shocks[econ_name]["Abundant_Solar_No_Fusion"],
            mu_c=commoditized.mu_c,
            mu_p=commoditized.mu_p,
        )
        for sig_c, sig_p, label in [
            (0.7, 0.7, "Gross Complements (σ < 1)"),
            (1.3, 1.2, "Weak Substitutes (σ slightly > 1)"),
            (1.8, 1.5, "Moderate Substitutes"),
            (2.5, 2.0, "Baseline Substitutes"),
            (3.5, 2.8, "Strong Substitutes"),
            (5.0, 3.5, "Near-Perfect Automation Substitutes"),
        ]:
            e_mod = replace(econ, sigma_c=sig_c, sigma_p=sig_p)
            res = solve_nested_ces_equilibrium(e_mod, base_shock)
            res["sigma_regime"] = label
            res["sigma_c"] = sig_c
            res["sigma_p"] = sig_p
            sigma_sweep.append(res)

    # 3. Market Structure comparison (Commoditized vs Oligopoly vs Singleton) on Abundant_Solar_No_Fusion
    market_comparison: list[dict] = []
    for econ_name, econ in econs.items():
        base_shock = shocks[econ_name]["Abundant_Solar_No_Fusion"]
        for mkt in markets:
            s = replace(base_shock, mu_c=mkt.mu_c, mu_p=mkt.mu_p)
            res = solve_nested_ces_equilibrium(econ, s)
            res["market_structure"] = mkt.name
            res["mu_c"] = mkt.mu_c
            res["mu_p"] = mkt.mu_p
            market_comparison.append(res)

    # 4. Three-sector Price Bifurcation & Chess Economy sweep (Abundant_Solar_No_Fusion, Commoditized)
    chess_sweep: list[dict] = []
    for econ_name, econ in econs.items():
        base_shock = replace(
            shocks[econ_name]["Abundant_Solar_No_Fusion"],
            mu_c=commoditized.mu_c,
            mu_p=commoditized.mu_p,
        )
        base_bif = bifs[econ_name]
        for beta_h, label in [
            (0.03, "Narrow Chess (3% — synthetic substitutes dominate)"),
            (0.08, "Modest Authenticity (8%)"),
            (0.12, "Baseline Authenticity (12%)"),
            (0.20, "Strong Authenticity (20%)"),
            (0.30, "Human-Centric Economy (30%)"),
        ]:
            # Rebalance beta_m and beta_p proportionally so beta_m + beta_p + beta_h == 1.0
            rem_orig = base_bif.beta_m + base_bif.beta_p
            rem_new = 1.0 - beta_h
            b_mod = replace(
                base_bif,
                name=label,
                beta_m=base_bif.beta_m * (rem_new / rem_orig),
                beta_p=base_bif.beta_p * (rem_new / rem_orig),
                beta_h=beta_h,
            )
            res = solve_three_sector_equilibrium(econ, base_shock, b_mod, baseline_bif=base_bif)
            res["beta_h"] = beta_h
            chess_sweep.append(res)

    # 5. Three-sector progression across Module 1 regimes + Distribution / Redistribution regimes
    three_sector_progression: list[dict] = []
    distribution_matrix: list[dict] = []

    for econ_name, econ in econs.items():
        base_bif = bifs[econ_name]
        profile = profiles[econ_name]

        # Compute exact 2026 baseline 3-sector GDP for zero-double-counting normalization
        ts_2026 = solve_three_sector_equilibrium(econ, shocks[econ_name]["Baseline_2026"], base_bif)
        baseline_total_gdp_m = float(ts_2026["total_gdp_in_material_units"])

        for scen_name in [
            "Baseline_2026",
            "Constrained_Transition",
            "Abundant_Solar_No_Fusion",
            "Fusion_Post_Scarcity",
        ]:
            s_base = shocks[econ_name][scen_name]
            # Use Oligopoly for realistic mid-2040s baseline in distribution check (plus Commoditized & Singleton!)
            if scen_name == "Baseline_2026":
                s_run = s_base
            else:
                s_run = replace(s_base, mu_c=oligopoly.mu_c, mu_p=oligopoly.mu_p)
            ts = solve_three_sector_equilibrium(econ, s_run, base_bif)
            ts["market_structure"] = "Baseline_2026" if scen_name == "Baseline_2026" else oligopoly.name
            three_sector_progression.append(ts)

            # Evaluate all 4 redistribution regimes for Baseline_2026, Abundant_Solar, and Fusion
            if scen_name in ("Baseline_2026", "Abundant_Solar_No_Fusion", "Fusion_Post_Scarcity"):
                for r_spec in redists:
                    dist_row = compute_distribution_outcomes(ts, profile, r_spec, baseline_total_gdp_m)
                    dist_row["market_structure"] = ts["market_structure"]
                    dist_row["positional_price_index"] = ts["positional_price_index_vs_material"]
                    distribution_matrix.append(dist_row)

        # Also compare Singleton vs Commoditized under Laissez_Faire & UBE on Abundant_Solar_No_Fusion
        for mkt in (markets[0], markets[2]):  # Commoditized & Singleton
            s_mkt = replace(shocks[econ_name]["Abundant_Solar_No_Fusion"], mu_c=mkt.mu_c, mu_p=mkt.mu_p)
            ts_mkt = solve_three_sector_equilibrium(econ, s_mkt, base_bif)
            for r_spec in (redists[0], redists[2], redists[3]):  # Laissez-Faire, UBI, UBE
                dist_row = compute_distribution_outcomes(ts_mkt, profile, r_spec, baseline_total_gdp_m)
                dist_row["market_structure"] = mkt.name
                dist_row["positional_price_index"] = ts_mkt["positional_price_index_vs_material"]
                distribution_matrix.append(dist_row)

    return {
        "regime_progression_material_ces": regime_progression,
        "sigma_sensitivity_abundant_solar": sigma_sweep,
        "market_structure_comparison": market_comparison,
        "chess_economy_sweep": chess_sweep,
        "three_sector_progression": three_sector_progression,
        "distribution_matrix": distribution_matrix,
        "wealth_profiles": {k: asdict(v) for k, v in profiles.items()},
        "redistribution_regimes": [asdict(r) for r in redists],
    }
