"""Frontier AI Lab vs. Host Sovereign State bargaining & capture game.

Models the strategic 3x3 game between a leading Frontier AI Lab (L) and its Host State (S)
embedded inside an international ASI race of intensity rho_race in [0, 1]:
  - Lab strategies:   Share_Equity_Comply, Regulatory_Capture_Lobby, Offshore_Arbitrage
  - State strategies: Constitutional_UBE_Tax, Nationalize_Command, Protect_National_Champion

Demonstrates three distinct strategic zones as international race pressure rho_race rises:
  1. Low race pressure (rho_race < 0.252): Cooperative Constitutional UBE is the unique Pure NE.
  2. Dual-NE coordination zone (0.252 <= rho_race <= 0.587): both Cooperative UBE and Capture
     are strict Pure NEs, resolved to Cooperative UBE via State legislative/Stackelberg leadership.
  3. High race pressure (rho_race >= 0.588, 0.60 on grid): Cooperative UBE ceases to be a NE and
     (Regulatory_Capture_Lobby, Protect_National_Champion) becomes the unique Pure NE!

Also evaluates Velocity_Preserving_Equity_Stake (passive sovereign equity stake without operational
slowdown), which keeps Cooperative Constitutional UBE a State-dominant Pure NE across all [0, 1].

See docs/decisions-and-assumptions.md entry A-028.
"""

from __future__ import annotations

LAB_STRATEGIES = (
    "Share_Equity_Comply",
    "Regulatory_Capture_Lobby",
    "Offshore_Arbitrage",
)

STATE_STRATEGIES = (
    "Constitutional_UBE_Tax",
    "Nationalize_Command",
    "Protect_National_Champion",
)


def _payoff_matrix(rho_race: float, rule_of_law: float = 0.70, allow_velocity_equity: bool = False) -> dict[tuple[str, str], tuple[float, float]]:
    """Construct exact (Lab payoff, State payoff) bimatrix for given race pressure rho_race in [0, 1].

    Payoffs are normalized to [0, 100] strategic utility units capturing:
      - Lab: post-tax economic rents, compute velocity/lead survival, regulatory autonomy.
      - State: citizen welfare/fiscal UBE revenue, geopolitical survival (not losing ASI race), domestic legitimacy.
    """
    r = max(0.0, min(1.0, float(rho_race)))
    law = max(0.1, min(1.0, float(rule_of_law)))

    # Geopolitical race penalty when regulatory friction or state bureaucracy slows frontier R&D.
    # Under Velocity-Preserving Sovereign Equity, the State takes a passive minority equity stake
    # without operational slowdown, removing velocity drag for BOTH Lab and State.
    tax_race_drag = (5.0 if allow_velocity_equity else 26.0) * r
    lab_comply_base = 73.0 if allow_velocity_equity else 68.0
    lab_comply_drag = (2.0 if allow_velocity_equity else 10.0) * r
    nat_race_drag = 38.0 * r  # Forced command nationalization causes talent flight & severe R&D slowdown
    capture_dom_cost = 18.0 * law  # Domestic legitimacy & inequality cost of letting a Singleton capture policy

    mat: dict[tuple[str, str], tuple[float, float]] = {
        # Row 0: Lab chooses Share_Equity_Comply (shares 30% equity/rents, stays onshore, complies)
        ("Share_Equity_Comply", "Constitutional_UBE_Tax"): (
            round(lab_comply_base - lab_comply_drag, 2),  # High stable rents + legal certainty
            round(86.0 - tax_race_drag, 2),  # Best domestic UBE + legitimacy, vulnerable only to extreme race drag
        ),
        ("Share_Equity_Comply", "Nationalize_Command"): (
            round(22.0, 2),  # Shareholders wiped out
            round(62.0 - nat_race_drag, 2),  # Full state control, but steep talent/velocity penalty in race
        ),
        ("Share_Equity_Comply", "Protect_National_Champion"): (
            round(74.0 + 4.0 * r, 2),  # Even higher rents if state waives tax voluntarily
            round(70.0 + 12.0 * r - 0.5 * capture_dom_cost, 2),  # Fast velocity, less UBE revenue
        ),
        # Row 1: Lab chooses Regulatory_Capture_Lobby (lobbies for deregulation, moats, & minimal tax)
        ("Regulatory_Capture_Lobby", "Constitutional_UBE_Tax"): (
            round(58.0 + 14.0 * r - 12.0 * law, 2),  # Under strong law & low race, fighting tax backfires; under high race, lobbying succeeds
            round(66.0 - 30.0 * r, 2),  # Protracted legal fight slows frontier lead sharply under high race pressure
        ),
        ("Regulatory_Capture_Lobby", "Nationalize_Command"): (
            round(16.0, 2),  # Hostile expropriation destroys lab equity
            round(56.0 - nat_race_drag, 2),  # Severe velocity disruption
        ),
        ("Regulatory_Capture_Lobby", "Protect_National_Champion"): (
            round(88.0 + 8.0 * r - 6.0 * law, 2),  # Massive Singleton rents + state moat!
            round(64.0 + 28.0 * r - capture_dom_cost, 2),  # Wins geopolitical ASI race, sacrifices domestic equality
        ),
        # Row 2: Lab chooses Offshore_Arbitrage (threatens to relocate weights/compute to permissive jurisdiction)
        ("Offshore_Arbitrage", "Constitutional_UBE_Tax"): (
            round(50.0 + 6.0 * r - 18.0 * law, 2),  # Export controls & sanctions punish offshoring under strong law
            round(48.0 - 34.0 * r, 2),  # Losing domestic frontier lab is catastrophic in a high-race world
        ),
        ("Offshore_Arbitrage", "Nationalize_Command"): (
            round(12.0, 2),  # Seizure of domestic assets + legal prosecution
            round(52.0 - 32.0 * r, 2),  # Emergency asset seizure
        ),
        ("Offshore_Arbitrage", "Protect_National_Champion"): (
            round(72.0 - 8.0 * law, 2),  # Less lucrative than domestic capture once state already protects
            round(58.0 + 10.0 * r - capture_dom_cost, 2),
        ),
    }
    return mat


def solve_lab_state_game(
    rho_race: float,
    rule_of_law: float = 0.70,
    allow_velocity_equity: bool = False,
) -> dict[str, object]:
    """Find all exact pure-strategy Nash equilibria and Stackelberg State-leader equilibrium."""
    mat = _payoff_matrix(rho_race, rule_of_law=rule_of_law, allow_velocity_equity=allow_velocity_equity)

    pure_nes: list[dict[str, object]] = []
    for l_strat in LAB_STRATEGIES:
        for s_strat in STATE_STRATEGIES:
            u_l, u_s = mat[(l_strat, s_strat)]
            # Check unilateral deviations for Lab
            best_l = max(mat[(l_alt, s_strat)][0] for l_alt in LAB_STRATEGIES)
            # Check unilateral deviations for State
            best_s = max(mat[(l_strat, s_alt)][1] for s_alt in STATE_STRATEGIES)
            if u_l >= best_l - 1e-9 and u_s >= best_s - 1e-9:
                pure_nes.append(
                    {
                        "lab_strategy": l_strat,
                        "state_strategy": s_strat,
                        "lab_payoff": u_l,
                        "state_payoff": u_s,
                    }
                )

    # Also compute State-leader Stackelberg outcome (State commits to a policy, Lab best-responds)
    stackelberg_candidates: list[dict[str, object]] = []
    for s_strat in STATE_STRATEGIES:
        best_l_strat = max(LAB_STRATEGIES, key=lambda l_s: mat[(l_s, s_strat)][0])
        u_l, u_s = mat[(best_l_strat, s_strat)]
        stackelberg_candidates.append(
            {
                "lab_strategy": best_l_strat,
                "state_strategy": s_strat,
                "lab_payoff": u_l,
                "state_payoff": u_s,
            }
        )
    stackelberg = max(stackelberg_candidates, key=lambda r: float(r["state_payoff"]))

    # Select canonical equilibrium: when multiple Pure Nash Equilibria exist, the Sovereign State
    # acts as legislative focal-point setter and selects the Pure NE with highest State payoff.
    if pure_nes:
        primary = max(pure_nes, key=lambda r: (float(r["state_payoff"]), float(r["lab_payoff"])))
        eq_type = "Pure_Nash_Equilibrium"
    else:
        primary = stackelberg
        eq_type = "Stackelberg_State_Leader"

    # Classify political-economy outcome
    ls, ss = str(primary["lab_strategy"]), str(primary["state_strategy"])
    if ss == "Constitutional_UBE_Tax" and ls == "Share_Equity_Comply":
        outcome_label = "Cooperative_Constitutional_UBE"
    elif ss == "Protect_National_Champion" and ls == "Regulatory_Capture_Lobby":
        outcome_label = "State_Fused_National_Champion_Singleton"
    elif ss == "Nationalize_Command":
        outcome_label = "Command_Nationalization"
    else:
        outcome_label = f"{ls}_vs_{ss}"

    return {
        "rho_race": round(float(rho_race), 3),
        "rule_of_law": round(float(rule_of_law), 3),
        "allow_velocity_equity": allow_velocity_equity,
        "equilibrium_type": eq_type,
        "num_pure_nash_equilibria": len(pure_nes),
        "is_unique_pure_ne": len(pure_nes) == 1,
        "outcome_label": outcome_label,
        "lab_strategy": ls,
        "state_strategy": ss,
        "lab_payoff": primary["lab_payoff"],
        "state_payoff": primary["state_payoff"],
        "pure_nash_equilibria": pure_nes,
        "stackelberg_outcome": stackelberg,
        "payoff_matrix": {
            f"{l_s}__{s_s}": {"lab": vals[0], "state": vals[1]} for (l_s, s_s), vals in mat.items()
        },
    }


def sweep_race_pressure_curve(rule_of_law: float = 0.70) -> dict[str, object]:
    """Sweep international ASI race pressure rho_race from 0.0 to 1.0 (baseline vs. velocity-equity)."""
    rhos = [round(i * 0.05, 2) for i in range(21)]
    baseline_curve = [solve_lab_state_game(r, rule_of_law=rule_of_law, allow_velocity_equity=False) for r in rhos]
    equity_curve = [solve_lab_state_game(r, rule_of_law=rule_of_law, allow_velocity_equity=True) for r in rhos]

    # Identify exact race-pressure tipping threshold where baseline flips to State-Fused Singleton
    tip_base = next(
        (float(x["rho_race"]) for x in baseline_curve if x["outcome_label"] == "State_Fused_National_Champion_Singleton"),
        None,
    )
    tip_eq = next(
        (float(x["rho_race"]) for x in equity_curve if x["outcome_label"] == "State_Fused_National_Champion_Singleton"),
        None,
    )

    canonical_scenarios = {
        "Low_Race_Treaty": solve_lab_state_game(0.15, rule_of_law=rule_of_law, allow_velocity_equity=False),
        "Moderate_Rivalry": solve_lab_state_game(0.50, rule_of_law=rule_of_law, allow_velocity_equity=False),
        "Existential_Superpower_Race": solve_lab_state_game(0.88, rule_of_law=rule_of_law, allow_velocity_equity=False),
        "High_Race_Velocity_Equity_Design": solve_lab_state_game(0.88, rule_of_law=rule_of_law, allow_velocity_equity=True),
    }

    return {
        "rule_of_law": rule_of_law,
        "tipping_rho_baseline": tip_base,
        "tipping_rho_velocity_equity": tip_eq,
        "canonical_scenarios": canonical_scenarios,
        "baseline_curve": baseline_curve,
        "velocity_equity_curve": equity_curve,
    }
