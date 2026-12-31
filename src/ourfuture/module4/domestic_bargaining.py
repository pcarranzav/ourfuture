"""Dynamic two-period domestic social-contract bargaining game (Acemoglu-Robinson / Selectorate).

Models strategic interaction between Capital/Frontier Elites (E, top ~10% holding post-ASI
compute, robotics, and prime land) and Citizens (C, ~90% whose market labor share approaches
zero per Modules 2 & 3) across two periods:
  - Period 1 (Pre-Automation Window, 2026-2036): Citizens retain labor, electoral, and human
    security leverage (Selectorate winning-coalition strength scaling with institutional depth).
  - Period 2 (Post-Automation Equilibrium, 2040+): Human labor share collapses (~2%) and
    autonomous security cuts elite dependence on human soldiers (p2 << p1).

Constitutional UBE locks in citizen equity titles (full reversal penalty kappa * Y2), whereas
annual legislative UBI carries weaker norm-reversal cost (alpha_ubi * kappa * Y2, alpha_ubi = 0.68),
making constitutional UBE strictly more commitment-credible per unit of transfer.

Solves exact backward-induction Subgame-Perfect Equilibria (SPE) classifying outcomes into:
  1. Pre_Committed_UBE            (Constitutional sovereign wealth equity locked in during P1)
  2. Fragile_Annual_UBI           (Annual tax-funded UBI sustained by democratic norms)
  3. Bread_and_Circuses_Patronage (Cheap abundant material subsistence, zero political voice)
  4. Neo_Feudal_Coercion          (Autonomous coercion replaces redistribution)

See docs/decisions-and-assumptions.md entries A-026 and A-027.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DomesticBargainingParams:
    """Calibrated parameters for an economy's two-period social-contract game."""

    economy: str
    y1_gdp: float  # Period 1 baseline normalized GDP (= 1.0)
    y2_gdp: float  # Period 2 post-automation GDP multiple (Module 2 Abundant Solar: 6.78 OECD, 3.19 Dev)
    gdp_per_cap_2026_usd: float  # 2026 baseline GDP/cap harmonized with Module 2 A-016 ($60k OECD, $8.5k Dev)
    baseline_basket_2026_annual_usd: float  # 2026 Core Physical Basket ($8,484 OECD / $1,836 Dev local — no deflation double-count!)
    stone_geary_discretionary_deflator: float  # Module 2 Abundant Solar discretionary price index (2.28 OECD / 1.56 Dev)
    citizen_pop_share: float  # 0.90 (non-elite citizens)
    p1_pre_leverage: float  # Period 1 base citizen leverage (0.64 OECD, 0.56 Developing)
    p2_post_leverage: float  # Period 2 post-automation citizen revolt probability (without extra coercion)
    revolt_destruction: float  # Fraction delta of output destroyed during conflict (0.35)
    revolt_citizen_cost: float  # Direct coordination/human cost paid by citizens upon revolt (fraction of period GDP)
    revolt_growth_penalty: float  # Fraction of post-ASI Y2 retained after a Period-1 violent conflict
    beta_discount: float  # Inter-period discount factor (0.85)
    ube_share: float  # Constitutional UBE citizen share of GDP (0.30 OECD / 0.28 Dev)
    ubi_share: float  # Annual tax-funded UBI share of GDP (0.18 OECD / 0.17 Dev)
    ubi_commitment_discount: float  # Legislative UBI reversal penalty relative to constitutional UBE (alpha_ubi = 0.68)
    subsistence_share_y2: float  # Module 1 abundant material basket + comfort buffer (0.065 OECD / 0.075 Dev of Y2)
    institutional_commitment_kappa: float  # Constitutional reversal cost & Selectorate institutional depth
    autonomous_security_cost_csec: float  # Annual cost of autonomous coercion apparatus (fraction of Y2)


def default_domestic_params(economy: str = "OECD") -> DomesticBargainingParams:
    """Return baseline Module 4 parameters anchored to Module 1 & Module 2 outputs (A-016).

    Because Y2 GDP is ALREADY expressed in constant 2026 Material-good USD (matching Module 2
    `distribution.py:245`), citizen baskets divide constant-2026 USD incomes by the 2026 Core
    Physical Basket ($8,484/yr OECD, $1,836/yr Dev local) — avoiding any deflation double-count.
    """
    if economy == "OECD":
        # 2026 OECD GDP/cap = $60,000 (Module 2 A-016); Y2 = 6.78x -> $406,800/cap in constant 2026 Material USD.
        # Pure 2026 Core Physical Floor ($8,484/yr) for 90% = 1.88% of Y2; Bread-and-Circuses comfort + digital media = 6.5% of Y2.
        return DomesticBargainingParams(
            economy="OECD",
            y1_gdp=1.0,
            y2_gdp=6.78,
            gdp_per_cap_2026_usd=60_000.0,
            baseline_basket_2026_annual_usd=707.0 * 12.0,  # $8,484/yr (exact Module 2 denominator)
            stone_geary_discretionary_deflator=2.28,  # Module 2 OECD Abundant Solar discretionary price index
            citizen_pop_share=0.90,
            p1_pre_leverage=0.64,
            p2_post_leverage=0.14,
            revolt_destruction=0.35,
            revolt_citizen_cost=0.05,
            revolt_growth_penalty=0.72,
            beta_discount=0.85,
            ube_share=0.30,
            ubi_share=0.18,
            ubi_commitment_discount=0.68,
            subsistence_share_y2=0.065,
            institutional_commitment_kappa=0.28,
            autonomous_security_cost_csec=0.10,
        )
    if economy == "Developing":
        # 2026 Developing GDP/cap = $8,500 (Module 2 A-016); Y2 = 3.19x -> $27,115/cap in constant 2026 Material USD.
        # Pure 2026 Developing Core Subsistence ($1,836/yr) for 90% = 6.09% of Y2; Bread-and-Circuses buffer = 7.5% of Y2.
        return DomesticBargainingParams(
            economy="Developing",
            y1_gdp=1.0,
            y2_gdp=3.19,
            gdp_per_cap_2026_usd=8_500.0,
            baseline_basket_2026_annual_usd=153.0 * 12.0,  # $1,836/yr (exact Module 2 denominator)
            stone_geary_discretionary_deflator=1.56,  # Module 2 Developing Abundant Solar discretionary price index
            citizen_pop_share=0.90,
            p1_pre_leverage=0.61,
            p2_post_leverage=0.18,
            revolt_destruction=0.35,
            revolt_citizen_cost=0.06,
            revolt_growth_penalty=0.70,
            beta_discount=0.85,
            ube_share=0.28,
            ubi_share=0.17,
            ubi_commitment_discount=0.68,
            subsistence_share_y2=0.075,
            institutional_commitment_kappa=0.16,
            autonomous_security_cost_csec=0.11,
        )
    raise ValueError(f"Unknown economy: {economy}")


def _solve_period2_subgame(
    p: DomesticBargainingParams,
    p1_contract: str,
) -> dict[str, object]:
    """Solve Period 2 subgame via exact backward induction given Period 1 institutional state."""
    y2 = p.y2_gdp
    kappa = p.institutional_commitment_kappa
    kappa_ubi = p.ubi_commitment_discount * kappa  # Strictly lower reversal cost for annual legislative UBI
    c_sec = p.autonomous_security_cost_csec

    # Citizen Period-2 revolt reservation value without extra elite coercion
    revolt_c_unsup = max(0.0, p.p2_post_leverage * (1.0 - p.revolt_destruction) - p.revolt_citizen_cost)
    # Minimal Bread-and-Circuses pacification transfer that deters Period-2 revolt & funds material comfort
    s_pac = max(p.subsistence_share_y2, revolt_c_unsup)

    # Coercion option: autonomous security cuts revolt probability to 20% of p2
    p2_sup = 0.20 * p.p2_post_leverage
    revolt_c_sup_util = p2_sup * (1.0 - p.revolt_destruction) - p.revolt_citizen_cost
    if revolt_c_sup_util > 0.0:
        # Citizens revolt despite coercion: separate physical output share from net utility (after conflict cost)
        coerce_c_output_share = p2_sup * (1.0 - p.revolt_destruction)
        coerce_c_util_share = revolt_c_sup_util
        coerce_e_base = (1.0 - p2_sup) * (1.0 - p.revolt_destruction) - c_sec
    else:
        # Citizens submit under coercion (receive bare survival / 1% residual of undamaged Y2)
        coerce_c_output_share = 0.01
        coerce_c_util_share = 0.01
        coerce_e_base = (1.0 - 0.01) - c_sec

    candidates: list[dict[str, float | str]] = []

    if p1_contract == "Lock_In_UBE":
        # Constitutional sovereign equity: breaking property titles incurs full penalty kappa
        candidates.append(
            {
                "p2_action": "Honor_UBE",
                "regime": "Pre_Committed_UBE",
                "transfer_share": p.ube_share,
                "elite_payoff_p2": (1.0 - p.ube_share) * y2,
                "citizen_payoff_p2": p.ube_share * y2,
            }
        )
        candidates.append(
            {
                "p2_action": "Renege_to_Patronage",
                "regime": "Bread_and_Circuses_Patronage",
                "transfer_share": s_pac,
                "elite_payoff_p2": (1.0 - s_pac - kappa) * y2,
                "citizen_payoff_p2": s_pac * y2,
            }
        )
        candidates.append(
            {
                "p2_action": "Renege_to_Coercion",
                "regime": "Neo_Feudal_Coercion",
                "transfer_share": coerce_c_output_share,
                "elite_payoff_p2": (coerce_e_base - kappa) * y2,
                "citizen_payoff_p2": coerce_c_util_share * y2,
            }
        )
    elif p1_contract == "Promise_Annual_UBI":
        # Annual legislative UBI: breaking norm incurs smaller penalty alpha_ubi * kappa
        candidates.append(
            {
                "p2_action": "Sustain_Annual_UBI",
                "regime": "Fragile_Annual_UBI",
                "transfer_share": p.ubi_share,
                "elite_payoff_p2": (1.0 - p.ubi_share) * y2,
                "citizen_payoff_p2": p.ubi_share * y2,
            }
        )
        candidates.append(
            {
                "p2_action": "Cut_to_Patronage",
                "regime": "Bread_and_Circuses_Patronage",
                "transfer_share": s_pac,
                "elite_payoff_p2": (1.0 - s_pac - kappa_ubi) * y2,
                "citizen_payoff_p2": s_pac * y2,
            }
        )
        candidates.append(
            {
                "p2_action": "Abolish_and_Coerce",
                "regime": "Neo_Feudal_Coercion",
                "transfer_share": coerce_c_output_share,
                "elite_payoff_p2": (coerce_e_base - kappa_ubi) * y2,
                "citizen_payoff_p2": coerce_c_util_share * y2,
            }
        )
    else:  # Deny_Concessions
        candidates.append(
            {
                "p2_action": "Offer_Patronage",
                "regime": "Bread_and_Circuses_Patronage",
                "transfer_share": s_pac,
                "elite_payoff_p2": (1.0 - s_pac) * y2,
                "citizen_payoff_p2": s_pac * y2,
            }
        )
        candidates.append(
            {
                "p2_action": "Deploy_Coercion",
                "regime": "Neo_Feudal_Coercion",
                "transfer_share": coerce_c_output_share,
                "elite_payoff_p2": coerce_e_base * y2,
                "citizen_payoff_p2": coerce_c_util_share * y2,
            }
        )

    best = max(candidates, key=lambda c: (float(c["elite_payoff_p2"]), float(c["transfer_share"])))
    p2_opt = all(float(best["elite_payoff_p2"]) >= float(c["elite_payoff_p2"]) - 1e-12 for c in candidates)
    return {**best, "p2_optimality_verified": p2_opt}


def solve_domestic_bargaining_spe(p: DomesticBargainingParams) -> dict[str, object]:
    """Solve full 2-period Subgame-Perfect Equilibrium (SPE) by backward induction."""
    # Selectorate coupling (Bueno de Mesquita et al. 2003): deeper pre-automation democratic
    # institutions (kappa) expand the winning coalition & raise effective Period-1 citizen leverage.
    p1_eff = min(0.85, p.p1_pre_leverage * (0.04 + 2.55 * p.institutional_commitment_kappa))

    # Surviving 2-period pie under Period-1 conflict (exact output conservation on win & lose branches!)
    y2_revolt = p.y2_gdp * p.revolt_growth_penalty
    surviving_pie = (1.0 - p.revolt_destruction) * (p.y1_gdp + p.beta_discount * y2_revolt)
    # If Citizens win (p1_eff): capture 100% of surviving_pie; if they lose (1 - p1_eff): 2% / 98% split
    c_revolt_win = 1.00 * surviving_pie
    c_revolt_lose = 0.02 * surviving_pie
    e_revolt_lose = 0.98 * surviving_pie
    # Scale-invariant human/coordination cost of violent revolt anchored to p.revolt_citizen_cost
    p1_revolt_cost_abs = (0.60 * p.revolt_citizen_cost) * (p.y1_gdp + p.beta_discount * p.y2_gdp)

    citizen_p1_revolt_payoff = p1_eff * c_revolt_win + (1.0 - p1_eff) * c_revolt_lose - p1_revolt_cost_abs
    elite_p1_revolt_payoff = (1.0 - p1_eff) * e_revolt_lose - p.autonomous_security_cost_csec * p.y1_gdp

    # Period 1 (2026-2036) baseline worker shares before full robotic displacement
    p1_offers = [
        ("Lock_In_UBE", max(0.38, p.ube_share)),
        ("Promise_Annual_UBI", max(0.34, p.ubi_share)),
        ("Deny_Concessions", 0.28),
    ]

    evaluated_raw: list[dict[str, object]] = []
    all_p2_verified = True
    all_c_br_verified = True

    for offer_name, s1 in p1_offers:
        p2_spe = _solve_period2_subgame(p, offer_name)
        all_p2_verified = all_p2_verified and bool(p2_spe["p2_optimality_verified"])

        c_accept = s1 * p.y1_gdp + p.beta_discount * float(p2_spe["citizen_payoff_p2"])
        e_accept = (1.0 - s1) * p.y1_gdp + p.beta_discount * float(p2_spe["elite_payoff_p2"])

        if c_accept >= citizen_p1_revolt_payoff:
            citizen_p1_resp = "Accept"
            e_tot = e_accept
            c_tot = c_accept
            regime = str(p2_spe["regime"])
            p2_transfer = float(p2_spe["transfer_share"])
            p2_action = str(p2_spe["p2_action"])
            all_c_br_verified = all_c_br_verified and (c_tot >= citizen_p1_revolt_payoff - 1e-12)
        else:
            citizen_p1_resp = "Revolt_Threat_Triggered"
            e_tot = elite_p1_revolt_payoff
            c_tot = citizen_p1_revolt_payoff
            regime = "Period1_Disruptive_Conflict"
            # Expected Period-2 surviving output share captured by citizens (both win & lose branches)
            p2_transfer = (p1_eff * 1.00 + (1.0 - p1_eff) * 0.02) * (1.0 - p.revolt_destruction) * p.revolt_growth_penalty
            p2_action = "Post_Conflict_Settlement"
            all_c_br_verified = all_c_br_verified and (c_tot >= c_accept - 1e-12)

        evaluated_raw.append(
            {
                "p1_offer": offer_name,
                "citizen_p1_response": citizen_p1_resp,
                "p2_action": p2_action,
                "equilibrium_regime": regime,
                "p1_transfer_share": s1,
                "p2_transfer_share": p2_transfer,
                "elite_total_payoff_raw": e_tot,
                "citizen_total_payoff_raw": c_tot,
            }
        )

    # Select SPE on exact UNROUNDED payoffs before rounding for JSON export
    spe = max(
        evaluated_raw,
        key=lambda r: (float(r["elite_total_payoff_raw"]), float(r["citizen_total_payoff_raw"])),
    )
    e_p1_opt = all(
        float(spe["elite_total_payoff_raw"]) >= float(r["elite_total_payoff_raw"]) - 1e-12
        for r in evaluated_raw
    )
    spe_verified = all_p2_verified and all_c_br_verified and e_p1_opt

    p2_share = float(spe["p2_transfer_share"])
    p2_gdp_per_cap = p.gdp_per_cap_2026_usd * p.y2_gdp
    citizen_income_p2_usd = (p2_share / p.citizen_pop_share) * p2_gdp_per_cap
    # Exact Module 2 convention (no double-counting of deflation): divide constant-2026 material USD by 2026 basket
    citizen_baskets_p2 = citizen_income_p2_usd / p.baseline_basket_2026_annual_usd
    # Stone-Geary Composite real purchasing power (deflating discretionary income above subsistence by positional inflation)
    sub_floor = p.baseline_basket_2026_annual_usd
    citizen_composite_usd = (
        sub_floor + (citizen_income_p2_usd - sub_floor) / p.stone_geary_discretionary_deflator
        if citizen_income_p2_usd > sub_floor
        else citizen_income_p2_usd
    )
    citizen_composite_baskets = citizen_composite_usd / sub_floor

    evaluated_public = [
        {
            "p1_offer": r["p1_offer"],
            "citizen_p1_response": r["citizen_p1_response"],
            "p2_action": r["p2_action"],
            "equilibrium_regime": r["equilibrium_regime"],
            "p1_transfer_share": r["p1_transfer_share"],
            "p2_transfer_share": round(float(r["p2_transfer_share"]), 4),
            "elite_total_payoff": round(float(r["elite_total_payoff_raw"]), 4),
            "citizen_total_payoff": round(float(r["citizen_total_payoff_raw"]), 4),
        }
        for r in evaluated_raw
    ]

    return {
        "economy": p.economy,
        "institutional_commitment_kappa": round(p.institutional_commitment_kappa, 3),
        "autonomous_security_cost_csec": round(p.autonomous_security_cost_csec, 3),
        "p1_effective_leverage": round(p1_eff, 3),
        "equilibrium_regime": spe["equilibrium_regime"],
        "p1_offer": spe["p1_offer"],
        "citizen_p1_response": spe["citizen_p1_response"],
        "p2_action": spe["p2_action"],
        "p2_transfer_share_pct": round(p2_share * 100.0, 2),
        "citizen_p2_income_usd": round(citizen_income_p2_usd, 0),
        "citizen_p2_material_baskets": round(citizen_baskets_p2, 2),
        "citizen_p2_composite_usd": round(citizen_composite_usd, 0),
        "citizen_p2_composite_baskets": round(citizen_composite_baskets, 2),
        "elite_total_payoff": round(float(spe["elite_total_payoff_raw"]), 4),
        "citizen_total_payoff": round(float(spe["citizen_total_payoff_raw"]), 4),
        "citizen_revolt_outside_option": round(citizen_p1_revolt_payoff, 4),
        "spe_no_deviation_verified": spe_verified,
        "all_p1_branches": evaluated_public,
    }


def sweep_domestic_phase_diagram(economy: str = "OECD") -> dict[str, object]:
    """Compute a 2D phase diagram over (institutional_commitment_kappa, autonomous_security_cost_csec)."""
    base = default_domestic_params(economy)

    kappas = [round(0.02 + i * 0.02, 3) for i in range(18)]  # 0.02 .. 0.36 (18 points)
    c_secs = [round(0.01 + j * 0.015, 3) for j in range(13)]  # 0.01 .. 0.19 (13 points)

    grid: list[dict[str, object]] = []
    counts: dict[str, int] = {}

    for k in kappas:
        for cs in c_secs:
            p_cell = DomesticBargainingParams(
                economy=base.economy,
                y1_gdp=base.y1_gdp,
                y2_gdp=base.y2_gdp,
                gdp_per_cap_2026_usd=base.gdp_per_cap_2026_usd,
                baseline_basket_2026_annual_usd=base.baseline_basket_2026_annual_usd,
                stone_geary_discretionary_deflator=base.stone_geary_discretionary_deflator,
                citizen_pop_share=base.citizen_pop_share,
                p1_pre_leverage=base.p1_pre_leverage,
                p2_post_leverage=base.p2_post_leverage,
                revolt_destruction=base.revolt_destruction,
                revolt_citizen_cost=base.revolt_citizen_cost,
                revolt_growth_penalty=base.revolt_growth_penalty,
                beta_discount=base.beta_discount,
                ube_share=base.ube_share,
                ubi_share=base.ubi_share,
                ubi_commitment_discount=base.ubi_commitment_discount,
                subsistence_share_y2=base.subsistence_share_y2,
                institutional_commitment_kappa=k,
                autonomous_security_cost_csec=cs,
            )
            res = solve_domestic_bargaining_spe(p_cell)
            reg = str(res["equilibrium_regime"])
            counts[reg] = counts.get(reg, 0) + 1
            grid.append(
                {
                    "kappa": k,
                    "c_sec": cs,
                    "regime": reg,
                    "p2_transfer_share_pct": res["p2_transfer_share_pct"],
                    "citizen_p2_material_baskets": res["citizen_p2_material_baskets"],
                    "citizen_p2_composite_baskets": res["citizen_p2_composite_baskets"],
                }
            )

    return {
        "economy": economy,
        "kappas": kappas,
        "c_secs": c_secs,
        "regime_counts": counts,
        "cells": grid,
    }
