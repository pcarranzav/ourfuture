"""Run Module 1 physical cost floor models and export data + visualizations."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from ourfuture.module1.plots import generate_all_plots
from ourfuture.module1.scenarios import run_all_scenarios


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    results_dir = repo_root / "results" / "module1"
    figures_dir = repo_root / "docs" / "figures"
    results_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    results = run_all_scenarios()

    summary_json = results_dir / "summary.json"
    summary_json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    # Export integrated scenario table as CSV
    scenarios = results["integrated_scenarios"]
    csv_path = results_dir / "scenario_table.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(scenarios[0].keys()))
        writer.writeheader()
        writer.writerows(scenarios)

    plots = generate_all_plots(results, figures_dir=figures_dir, results_dir=results_dir)

    print("Module 1 run complete.")
    print(f"  JSON: {summary_json.relative_to(repo_root)}")
    print(f"  CSV:  {csv_path.relative_to(repo_root)}")
    for p in plots:
        print(f"  Plot: {p.relative_to(repo_root)}")

    print("\nIntegrated Scenario Summary (v1.1):")
    for row in scenarios:
        print(
            f"  {row['scenario']:26s} | "
            f"Power ${row['energy_usd_per_kwh']:.3f}/kWh | "
            f"Cog ${row['cognitive_usd_per_human_hr']:.5f}/hr | "
            f"Robot ${row['robot_usd_per_human_hr']:.2f}/hr | "
            f"Food ${row['food_usd_per_person_day']:.2f}/day | "
            f"Water ${row['water_usd_per_m3']:.2f}/m3 | "
            f"Basket ${row['basic_basket_per_person_usd_month']:.0f}/person/mo"
        )


if __name__ == "__main__":
    main()
