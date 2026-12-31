"""Run Module 3 transition dynamics & demographic simulations and export data + figures."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from ourfuture.module3.plots import generate_module3_plots
from ourfuture.module3.scenarios import run_all_module3_scenarios


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    results_dir = repo_root / "results" / "module3"
    figures_dir = repo_root / "docs" / "figures"
    results_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    results = run_all_module3_scenarios()

    summary_json = results_dir / "summary.json"
    summary_json.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    # Flatten all annual transition series to CSV
    all_annual = [row for t in results["transitions"] for row in t["annual"]]
    csv_path = results_dir / "transition_timeseries.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(all_annual[0].keys()))
        writer.writeheader()
        writer.writerows(all_annual)

    plots = generate_module3_plots(results, figures_dir=figures_dir, results_dir=results_dir)

    print("Module 3 run complete.")
    print(f"  JSON: {summary_json.relative_to(repo_root)}")
    print(f"  CSV:  {csv_path.relative_to(repo_root)}")
    for p in plots:
        print(f"  Plot: {p.relative_to(repo_root)}")

    print("\nTransition Summaries (2026–2056):")
    for s in results["transition_summaries"]:
        gap_str = f"{s['decoupling_gap_years']:+d}y" if s["decoupling_gap_years"] is not None else "n/a"
        phys_yr = str(s["peak_phys_hump_year"]) if s["peak_phys_hump_year"] is not None else "none"
        print(
            f"  {s['economy']:10s} | {s['path']:25s} | "
            f"Peak U {s['peak_unemployment_pct']:4.1f}% ({s['peak_unemployment_year']}) | "
            f"CogPk {s['peak_cog_hump_year']} -> PhysPk {phys_yr} (gap {gap_str}) | "
            f"Peak Legacy Deficit {s['peak_legacy_deficit_pct_gdp']:5.1f}% GDP ({s['peak_legacy_deficit_year']})"
        )

    print("\nDebt & Asset Repricing (OECD Baseline Messy Middle):")
    for d in results["debt_summaries"]:
        if d["economy"] == "OECD":
            print(
                f"  {d['monetary_regime']:22s} | Peak Rural LTV {d['peak_rural_ltv_pct']:5.1f}% ({d['peak_rural_ltv_year']}) | "
                f"Underwater {d['rural_underwater_years']:2d} yrs | Prime Equity 2050 {d['prime_equity_2050_multiple']:4.1f}x"
            )

    print("\nGlobal Demographics (2026–2101):")
    for dm in results["demographic_summaries"]:
        print(
            f"  {dm['regime']:28s} | 2026 {dm['world_pop_2026_b']:.2f}B -> 2056 {dm['world_pop_2056_b']:.2f}B -> "
            f"2101 {dm['world_pop_2101_b']:.2f}B | Peak {dm['peak_pop_b']:.2f}B ({dm['peak_pop_year']}) | "
            f"MedAge 2101 {dm['world_median_age_2101']:.1f} | 65+ {dm['world_65_plus_pct_2101']:.1f}%"
        )


if __name__ == "__main__":
    main()
