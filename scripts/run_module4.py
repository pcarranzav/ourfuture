"""Run all Module 4 models, export JSON/CSV results, and regenerate figures."""

from __future__ import annotations

from pathlib import Path

from ourfuture.module4.plots import generate_all_module4_plots
from ourfuture.module4.scenarios import export_module4_outputs, run_all_module4_scenarios


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    results_dir = root / "results" / "module4"
    fig_dir = root / "docs" / "figures"

    results = run_all_module4_scenarios()
    json_path, csv_path = export_module4_outputs(results, results_dir)
    plot_paths = generate_all_module4_plots(results, fig_dir, results_dir)

    print("Module 4 run complete.")
    print(f"  JSON: {json_path.relative_to(root)}")
    print(f"  CSV:  {csv_path.relative_to(root)}")
    for p in plot_paths:
        print(f"  Plot: {p.relative_to(root)}")

    print("\nDomestic Social-Contract Equilibria (SPE):")
    for k, v in results["domestic_bargaining"]["canonical_scenarios"].items():  # type: ignore[union-attr]
        print(
            f"  {k:32s} | Regime {v['equilibrium_regime']:28s} | "
            f"P2 Share {v['p2_transfer_share_pct']:5.1f}% | Baskets {v['citizen_p2_material_baskets']:5.2f}x | Verified={v['spe_no_deviation_verified']}"
        )

    print("\nPhase Diagram Regime Counts:")
    for econ, pd in results["domestic_bargaining"]["phase_diagrams"].items():  # type: ignore[union-attr]
        print(f"  {econ:10s} | {pd['regime_counts']}")

    sc = results["state_capture"]
    print(
        f"\nFrontier Lab vs. Host State Capture: Tipping rho_race = {sc['tipping_rho_baseline']} "
        f"(Velocity Equity tipping = {sc['tipping_rho_velocity_equity']})"
    )
    for k, v in sc["canonical_scenarios"].items():  # type: ignore[union-attr]
        print(f"  {k:34s} | {v['outcome_label']:40s} | Lab {v['lab_payoff']:5.1f} | State {v['state_payoff']:5.1f}")

    print("\n3-Bloc International Diffusion Regimes (~2045):")
    for r in results["geopolitics"]["regimes"]:  # type: ignore[index]
        print(
            f"  {r['regime']:32s} | WorldAvg {r['world_avg_oecd_baskets']:5.2f}x OECD | "
            f"LaborAbund {r['labor_abundant_oecd_baskets']:4.2f}x OECD ({r['labor_abundant_local_baskets']:4.2f}x Local) | "
            f"Gap {r['frontier_to_labor_welfare_ratio']:5.1f}x"
        )
    sg = results["geopolitics"]["superpower_diffusion_game"]  # type: ignore[index]
    print(f"  Superpower 2-Player NE: {sg['pure_nash_equilibria']}")


if __name__ == "__main__":
    main()
