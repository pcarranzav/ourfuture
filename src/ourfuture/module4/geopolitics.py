"""3-Bloc International Diffusion & Strategic Trade Game.

Models strategic interdependence across three global sovereign blocs summing to 8.20B people
(2026 UN WPP baseline) anchored to Module 1 physical baskets & Module 2 macro abundance:
  1. Frontier_Superpowers      (1.80B: US, China, allied EUV/compute hubs)
  2. Resource_Rich_States      (1.90B: copper/lithium/NdPr & ultra-cheap sunbelt energy exporters)
  3. Labor_Abundant_Developing (4.50B: economies historically reliant on BPO & low-wage manufacturing)

Evaluates three post-transition (~2045) international equilibria:
  - Open_Commodity_Diffusion     (Open-weight AI + competitive robotic exports near Module 1 floors)
  - Mercantilist_Export_Controls (Compute/robotics cartel met by Resource-Rich mineral retaliation)
  - Bipolar_Tech_Bloc_Competition (Two rival superpowers bidding down hardware/subsidies for allies)

Also solves a 2-Superpower (Power A vs. Power B) strategic export-control game showing why
unilateral export controls unravel unless superpowers collude—pushing rivalries toward Bipolar
Patronage rather than a monolithic global exclusion cartel.

See docs/decisions-and-assumptions.md entries A-029 and A-030.
"""

from __future__ import annotations

from dataclasses import dataclass

# Consistent 2026 Core Physical Basket denominators (exact Module 2 convention — NO deflation double-count!).
# Because `eff_gdp_per_cap` is already measured in constant-2026 Material-good USD (via `real_gdp_mult`),
# dividing by 2026 basket costs ($8,484/yr OECD, $1,836/yr Developing local) measures exact physical multiples.
OECD_BASE_2026_BASKET_USD = 707.0 * 12.0  # $8,484/yr (Module 1 2026 OECD 4-commodity physical floor)
DEV_LOCAL_2026_BASKET_USD = 153.0 * 12.0  # $1,836/yr (Module 1 2026 Developing local subsistence floor)


@dataclass(frozen=True)
class BlocProfile:
    """2026 baseline profile of a global geopolitical bloc."""

    name: str
    pop_billions: float
    gdp_per_cap_2026_usd: float
    baskets_oecd_2026: float  # Real 2026 consumption in 2026 OECD material baskets ($8,484/yr)
    baskets_local_2026: float  # Real 2026 consumption in local subsistence baskets
    compute_control_share: float
    critical_mineral_share: float
    bpo_mfg_export_exposure: float  # Vulnerability to cognitive BPO + robotic manufacturing displacement


def default_global_blocs() -> list[BlocProfile]:
    """Three sovereign blocs partitioning 8.20B humanity (exact conservation).

    2026 baseline baskets apply the same 48% broad household consumption share used in 2045
    against Module 1's 2026 OECD basket ($8,484/yr) and Developing local subsistence ($1,836/yr).
    """
    cons_0 = 0.48
    oecd_2026_yr = 707.0 * 12.0  # $8,484/yr (Module 1)
    return [
        BlocProfile(
            name="Frontier_Superpowers",
            pop_billions=1.80,
            gdp_per_cap_2026_usd=36_000.0,  # Blended US/allied high-income + China upper-middle income
            baskets_oecd_2026=round((36_000.0 * cons_0) / oecd_2026_yr, 2),
            baskets_local_2026=round((36_000.0 * cons_0) / oecd_2026_yr, 2),
            compute_control_share=0.90,
            critical_mineral_share=0.22,
            bpo_mfg_export_exposure=0.18,
        ),
        BlocProfile(
            name="Resource_Rich_States",
            pop_billions=1.90,
            gdp_per_cap_2026_usd=13_500.0,  # Gulf, Australia, Canada, Brazil, Chile/Peru, Indonesia, DRC blend
            baskets_oecd_2026=round((13_500.0 * cons_0) / oecd_2026_yr, 2),
            baskets_local_2026=round((13_500.0 * cons_0) / DEV_LOCAL_2026_BASKET_USD, 2),
            compute_control_share=0.07,
            critical_mineral_share=0.66,
            bpo_mfg_export_exposure=0.15,
        ),
        BlocProfile(
            name="Labor_Abundant_Developing",
            pop_billions=4.50,
            gdp_per_cap_2026_usd=4_200.0,  # South/SE Asia & labor-abundant Africa/LatAm
            baskets_oecd_2026=round((4_200.0 * cons_0) / oecd_2026_yr, 2),
            baskets_local_2026=round((4_200.0 * cons_0) / DEV_LOCAL_2026_BASKET_USD, 2),
            compute_control_share=0.03,
            critical_mineral_share=0.12,
            bpo_mfg_export_exposure=0.58,
        ),
    ]


def solve_geopolitical_regimes(blocs: list[BlocProfile] | None = None) -> list[dict[str, object]]:
    """Compute equilibrium material welfare, trade leverage, and stability across 3 international regimes."""
    bloc_list = blocs if blocs is not None else default_global_blocs()
    bmap = {b.name: b for b in bloc_list}

    regimes_spec = [
        {
            "regime": "Open_Commodity_Diffusion",
            "description": "Open-weight ASI models + competitive robotic exports near Module 1 cost floors + open mineral trade.",
            "defense_drag_frontier": 0.02,
            # Effective real output multiplier (2045 vs 2026) & effective material basket price access
            "outcomes": {
                "Frontier_Superpowers": {
                    "real_gdp_mult": 5.60,  # Full Module 2 abundance + cheap global minerals
                    "robot_price_premium": 1.00,  # Module 1 floor ($0.68/hr)
                    "terms_of_trade_mult": 1.00,
                    "ubi_fiscal_feasibility": "High (Domestic Capital/UBE Surplus)",
                    "instability_index": 0.18,
                },
                "Resource_Rich_States": {
                    "real_gdp_mult": 3.85,  # High mineral volume + full robotics/solar adoption
                    "robot_price_premium": 1.08,
                    "terms_of_trade_mult": 1.18,  # Strong copper/NdPr/sunbelt demand
                    "ubi_fiscal_feasibility": "High (Sovereign Resource + Solar Fund)",
                    "instability_index": 0.20,
                },
                "Labor_Abundant_Developing": {
                    "real_gdp_mult": 2.95,  # Open weights + domestic solar + affordable imported/licensed robots
                    "robot_price_premium": 1.15,
                    "terms_of_trade_mult": 0.92,  # Mild BPO/textile export erosion offset by cheap capital imports
                    "ubi_fiscal_feasibility": "Moderate-High (Domestic Solar/Robotics Tax + Open AI)",
                    "instability_index": 0.28,
                },
            },
        },
        {
            "regime": "Bipolar_Tech_Bloc_Competition",
            "description": "Two rival superpowers compete for mineral and diplomatic alignment via subsidized robotics & compute spheres (+6% defense overhead).",
            "defense_drag_frontier": 0.06,
            "outcomes": {
                "Frontier_Superpowers": {
                    "real_gdp_mult": 4.95,  # Split standards + defense burden + patronage subsidies
                    "robot_price_premium": 1.12,
                    "terms_of_trade_mult": 0.96,
                    "ubi_fiscal_feasibility": "High (National Champion Equity Tax)",
                    "instability_index": 0.42,
                },
                "Resource_Rich_States": {
                    "real_gdp_mult": 4.25,  # Swing-bloc bidding war maximizes mineral & energy rents!
                    "robot_price_premium": 0.95,  # Superpowers subsidize hardware to lock in mineral supply
                    "terms_of_trade_mult": 1.38,
                    "ubi_fiscal_feasibility": "Very High (Dual-Bloc Bidding Rents)",
                    "instability_index": 0.26,
                },
                "Labor_Abundant_Developing": {
                    "real_gdp_mult": 2.30,  # Rival patronage spheres supply discounted robotics & open-ish AI
                    "robot_price_premium": 1.28,
                    "terms_of_trade_mult": 0.85,
                    "ubi_fiscal_feasibility": "Moderate (Bloc Infrastructure Credit + Local Solar)",
                    "instability_index": 0.46,
                },
            },
        },
        {
            "regime": "Mercantilist_Export_Controls",
            "description": "Frontier compute & robotics export cartel extracts Singleton API rents; Resource-Rich states retaliate with mineral counter-embargoes; Labor-Abundant states are excluded.",
            "defense_drag_frontier": 0.05,
            "outcomes": {
                "Frontier_Superpowers": {
                    "real_gdp_mult": 4.10,  # Resource counter-embargo raises buildout cost ~35% + lost global market
                    "robot_price_premium": 1.35,
                    "terms_of_trade_mult": 1.05,
                    "ubi_fiscal_feasibility": "High (Cartel Monopoly Rents)",
                    "instability_index": 0.52,
                },
                "Resource_Rich_States": {
                    "real_gdp_mult": 3.10,  # High mineral cartel prices offset slower robotics access
                    "robot_price_premium": 1.95,
                    "terms_of_trade_mult": 1.48,  # Severe mineral bottleneck rents
                    "ubi_fiscal_feasibility": "Moderate-High (Mineral Cartel Rents)",
                    "instability_index": 0.44,
                },
                "Labor_Abundant_Developing": {
                    "real_gdp_mult": 1.18,  # BPO + low-wage manufacturing collapse while compute/robots stay gated!
                    "robot_price_premium": 3.40,
                    "terms_of_trade_mult": 0.58,  # Acute terms-of-trade collapse
                    "ubi_fiscal_feasibility": "Critical Failure (No Tax Base, Expensive Imports)",
                    "instability_index": 0.82,
                },
            },
        },
    ]

    results: list[dict[str, object]] = []
    for rspec in regimes_spec:
        bloc_rows: list[dict[str, object]] = []
        world_pop = sum(b.pop_billions for b in bloc_list)
        world_weighted_oecd_baskets = 0.0

        for bname, o in rspec["outcomes"].items():
            b = bmap[bname]
            # Effective per-capita real income (2045 USD) net of terms-of-trade and frontier defense drag
            defense_mult = (1.0 - float(rspec["defense_drag_frontier"])) if bname == "Frontier_Superpowers" else 0.98
            eff_gdp_per_cap = b.gdp_per_cap_2026_usd * float(o["real_gdp_mult"]) * float(o["terms_of_trade_mult"]) * defense_mult

            # Consistent constant-2026 material-USD basket denominator (NO deflation double-count!).
            # Export-control hardware premiums (`robot_price_premium > 1.0`) raise effective local basket cost.
            eff_oecd_basket = OECD_BASE_2026_BASKET_USD * (0.45 + 0.55 * float(o["robot_price_premium"]))
            eff_local_basket = DEV_LOCAL_2026_BASKET_USD * (0.50 + 0.50 * float(o["robot_price_premium"]))

            # Broad citizen access assumes 48% of GDP reaches household consumption (realistic post-redistribution mix;
            # under Mercantilist exclusion in Labor-Abundant states, informal/fiscal squeeze lowers reach to 38%)
            cons_share = 0.38 if (rspec["regime"] == "Mercantilist_Export_Controls" and bname == "Labor_Abundant_Developing") else 0.48
            cons_per_cap_usd = eff_gdp_per_cap * cons_share

            oecd_baskets = cons_per_cap_usd / eff_oecd_basket
            local_baskets = cons_per_cap_usd / eff_local_basket
            world_weighted_oecd_baskets += oecd_baskets * (b.pop_billions / world_pop)

            bloc_rows.append(
                {
                    "bloc": bname,
                    "pop_billions": b.pop_billions,
                    "eff_gdp_per_cap_usd": round(eff_gdp_per_cap, 0),
                    "eff_oecd_basket_annual_usd": round(eff_oecd_basket, 0),
                    "oecd_standard_baskets_per_cap": round(oecd_baskets, 2),
                    "local_subsistence_baskets_per_cap": round(local_baskets, 2),
                    "robot_price_premium": float(o["robot_price_premium"]),
                    "terms_of_trade_mult": float(o["terms_of_trade_mult"]),
                    "ubi_fiscal_feasibility": o["ubi_fiscal_feasibility"],
                    "instability_index": float(o["instability_index"]),
                }
            )

        frontier_row = next(r for r in bloc_rows if r["bloc"] == "Frontier_Superpowers")
        labor_row = next(r for r in bloc_rows if r["bloc"] == "Labor_Abundant_Developing")
        global_gap_ratio = float(frontier_row["oecd_standard_baskets_per_cap"]) / max(
            1e-6, float(labor_row["oecd_standard_baskets_per_cap"])
        )

        results.append(
            {
                "regime": rspec["regime"],
                "description": rspec["description"],
                "world_avg_oecd_baskets": round(world_weighted_oecd_baskets, 2),
                "frontier_to_labor_welfare_ratio": round(global_gap_ratio, 2),
                "labor_abundant_oecd_baskets": labor_row["oecd_standard_baskets_per_cap"],
                "labor_abundant_local_baskets": labor_row["local_subsistence_baskets_per_cap"],
                "labor_abundant_instability": labor_row["instability_index"],
                "blocs": bloc_rows,
            }
        )

    return results


def solve_superpower_diffusion_game() -> dict[str, object]:
    """Symmetric 2-Superpower (Power A vs. Power B) strategic export-policy game.

    Strategies: Open_Export, Subsidize_Ally_Bloc (Bipolar Patronage), Restrict_Cartel (Mercantilist).
    Demonstrates why unilateral export controls fail: if Power A restricts while Power B offers
    Subsidize_Ally_Bloc or Open_Export, Power B captures non-aligned mineral supply & global
    standards! Thus the unique non-cooperative Nash Equilibrium is (Subsidize_Ally_Bloc,
    Subsidize_Ally_Bloc) — Bipolar Tech-Bloc Competition — whereas Open_Commodity_Diffusion
    is Pareto-superior for global welfare if treaty-coordinated!
    """
    strats = ("Open_Export", "Subsidize_Ally_Bloc", "Restrict_Cartel")
    # Symmetric payoffs (Power A, Power B) in strategic utility units
    payoffs: dict[tuple[str, str], tuple[float, float]] = {
        ("Open_Export", "Open_Export"): (84.0, 84.0),  # Highest global pie, zero defense drag
        ("Open_Export", "Subsidize_Ally_Bloc"): (66.0, 88.0),  # Rival locks in mineral & standards sphere!
        ("Open_Export", "Restrict_Cartel"): (90.0, 52.0),  # Restricting unilaterally hands global market to open rival!
        ("Subsidize_Ally_Bloc", "Open_Export"): (88.0, 66.0),
        ("Subsidize_Ally_Bloc", "Subsidize_Ally_Bloc"): (76.0, 76.0),  # Unique Nash Equilibrium (Bipolar Competition)
        ("Subsidize_Ally_Bloc", "Restrict_Cartel"): (94.0, 48.0),  # Patronage rival sweeps mineral & developing blocs!
        ("Restrict_Cartel", "Open_Export"): (52.0, 90.0),
        ("Restrict_Cartel", "Subsidize_Ally_Bloc"): (48.0, 94.0),
        ("Restrict_Cartel", "Restrict_Cartel"): (68.0, 68.0),  # Collusive cartel (unstable without binding singleton/duopoly pact)
    }

    pure_nes: list[dict[str, object]] = []
    for sa in strats:
        for sb in strats:
            ua, ub = payoffs[(sa, sb)]
            best_a = max(payoffs[(a_alt, sb)][0] for a_alt in strats)
            best_b = max(payoffs[(sa, b_alt)][1] for b_alt in strats)
            if ua >= best_a - 1e-9 and ub >= best_b - 1e-9:
                pure_nes.append({"power_a": sa, "power_b": sb, "payoff_a": ua, "payoff_b": ub})

    return {
        "strategies": list(strats),
        "pure_nash_equilibria": pure_nes,
        "pareto_optimal_cooperative": {
            "power_a": "Open_Export",
            "power_b": "Open_Export",
            "payoff_a": 84.0,
            "payoff_b": 84.0,
        },
        "game_structure_insight": (
            "Prisoner's-Dilemma-style geopolitical rivalry makes Bipolar Tech-Bloc Competition "
            "(Subsidize_Ally_Bloc, Subsidize_Ally_Bloc) the unique non-cooperative Nash Equilibrium: "
            "unilateral export restriction is strictly dominated because the rival superpower sweeps "
            "global mineral supply and standards. Mercantilist exclusion only persists under a global "
            "Singleton or binding superpower cartel."
        ),
        "payoff_matrix": {f"{sa}__{sb}": {"power_a": v[0], "power_b": v[1]} for (sa, sb), v in payoffs.items()},
    }
