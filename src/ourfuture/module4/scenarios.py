"""Scenario orchestrator and data exporter for Module 4."""

from __future__ import annotations

import csv
import json
from dataclasses import replace
from pathlib import Path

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
from ourfuture.module4.state_capture import sweep_race_pressure_curve


def run_all_module4_scenarios() -> dict[str, object]:
    """Run all Module 4 game-theory, state-capture, and 3-bloc geopolitical models."""
    # 1. Domestic social-contract SPE canonical scenarios (OECD & Developing)
    oecd_base = default_domestic_params("OECD")
    dev_base = default_domestic_params("Developing")

    domestic_canonical = {
        "OECD_Constitutional_UBE": solve_domestic_bargaining_spe(
            replace(oecd_base, institutional_commitment_kappa=0.30, autonomous_security_cost_csec=0.10)
        ),
        "OECD_Fragile_UBI": solve_domestic_bargaining_spe(
            replace(oecd_base, institutional_commitment_kappa=0.20, autonomous_security_cost_csec=0.10)
        ),
        "OECD_Bread_and_Circuses": solve_domestic_bargaining_spe(
            replace(oecd_base, institutional_commitment_kappa=0.06, autonomous_security_cost_csec=0.10)
        ),
        "OECD_Neo_Feudal_Coercion": solve_domestic_bargaining_spe(
            replace(oecd_base, institutional_commitment_kappa=0.04, autonomous_security_cost_csec=0.025)
        ),
        "Developing_Constitutional_UBE": solve_domestic_bargaining_spe(
            replace(dev_base, institutional_commitment_kappa=0.30, autonomous_security_cost_csec=0.11)
        ),
        "Developing_Fragile_UBI": solve_domestic_bargaining_spe(
            replace(dev_base, institutional_commitment_kappa=0.20, autonomous_security_cost_csec=0.11)
        ),
        "Developing_Bread_and_Circuses": solve_domestic_bargaining_spe(
            replace(dev_base, institutional_commitment_kappa=0.06, autonomous_security_cost_csec=0.11)
        ),
        "Developing_Neo_Feudal_Coercion": solve_domestic_bargaining_spe(
            replace(dev_base, institutional_commitment_kappa=0.04, autonomous_security_cost_csec=0.025)
        ),
    }

    domestic_phase_diagrams = {
        "OECD": sweep_domestic_phase_diagram("OECD"),
        "Developing": sweep_domestic_phase_diagram("Developing"),
    }

    # 2. Frontier AI Lab vs. Host State capture game
    state_capture = sweep_race_pressure_curve(rule_of_law=0.70)

    # 3. 3-Bloc International Geopolitics & 2-Superpower Diffusion Game
    blocs = default_global_blocs()
    geopolitics_regimes = solve_geopolitical_regimes(blocs)
    superpower_game = solve_superpower_diffusion_game()

    return {
        "module": "Module 4: Game Theory, Social Contracts & Geopolitics",
        "version": "1.0",
        "domestic_bargaining": {
            "canonical_scenarios": domestic_canonical,
            "phase_diagrams": domestic_phase_diagrams,
        },
        "state_capture": state_capture,
        "geopolitics": {
            "blocs_2026": [
                {
                    "name": b.name,
                    "pop_billions": b.pop_billions,
                    "gdp_per_cap_2026_usd": b.gdp_per_cap_2026_usd,
                    "baskets_oecd_2026": b.baskets_oecd_2026,
                    "baskets_local_2026": b.baskets_local_2026,
                    "compute_control_share": b.compute_control_share,
                    "critical_mineral_share": b.critical_mineral_share,
                    "bpo_mfg_export_exposure": b.bpo_mfg_export_exposure,
                }
                for b in blocs
            ],
            "regimes": geopolitics_regimes,
            "superpower_diffusion_game": superpower_game,
        },
    }


def export_module4_outputs(results: dict[str, object], out_dir: Path) -> tuple[Path, Path]:
    """Write strict RFC 8259 JSON summary and CSV geopolitical table."""
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "summary.json"
    csv_path = out_dir / "geopolitics_table.csv"

    json_path.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    geo_regimes = results["geopolitics"]["regimes"]  # type: ignore[index]
    fieldnames = [
        "regime",
        "bloc",
        "pop_billions",
        "eff_gdp_per_cap_usd",
        "eff_oecd_basket_annual_usd",
        "oecd_standard_baskets_per_cap",
        "local_subsistence_baskets_per_cap",
        "robot_price_premium",
        "terms_of_trade_mult",
        "instability_index",
        "ubi_fiscal_feasibility",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for reg in geo_regimes:
            for row in reg["blocs"]:
                writer.writerow({"regime": reg["regime"], **row})

    return json_path, csv_path
