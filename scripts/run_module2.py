"""Run Module 2 macroeconomic & distribution models and export data + visualizations."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from ourfuture.module2.plots import generate_module2_plots
from ourfuture.module2.scenarios import run_all_module2_scenarios


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    results_dir = repo_root / "results" / "module2"
    figures_dir = repo_root / "docs" / "figures"
    results_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    results = run_all_module2_scenarios()

    summary_json = results_dir / "summary.json"
    summary_json.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    # Export distribution matrix as CSV
    dist_rows = results["distribution_matrix"]
    csv_path = results_dir / "distribution_table.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(dist_rows[0].keys()))
        writer.writeheader()
        writer.writerows(dist_rows)

    plots = generate_module2_plots(results, figures_dir=figures_dir, results_dir=results_dir)

    print("Module 2 run complete.")
    print(f"  JSON: {summary_json.relative_to(repo_root)}")
    print(f"  CSV:  {csv_path.relative_to(repo_root)}")
    for p in plots:
        print(f"  Plot: {p.relative_to(repo_root)}")

    print("\nMaterial CES Progression (Commoditized AI):")
    for r in results["regime_progression_material_ces"]:
        print(
            f"  {r['economy']:10s} | {r['shock']:25s} | "
            f"Y_M {r['real_output_y_m']:5.2f}x | "
            f"Labor {r['share_human_labor_total']*100:5.1f}% | "
            f"Land {r['share_land_resources']*100:5.1f}% | "
            f"w_c ${r['w_c_real_usd_hr']:6.2f}/hr | w_p ${r['w_p_real_usd_hr']:5.2f}/hr"
        )


if __name__ == "__main__":
    main()
