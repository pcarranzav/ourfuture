"""Integrated Module 3 scenario runner: Transition Dynamics (2026–2056) & Demographics (2026–2101)."""

from __future__ import annotations

from .debt_assets import default_monetary_regimes, simulate_debt_and_asset_repricing
from .demographics import default_demographic_regimes, simulate_demographic_regime
from .labor_transition import default_labor_fiscal_specs, simulate_labor_and_fiscal_transition
from .trajectories import default_transition_paths


def run_all_module3_scenarios() -> dict[str, object]:
    """Execute all Module 3 dynamic transition, debt/asset, and demographic simulations."""
    paths = default_transition_paths()
    lf_specs = default_labor_fiscal_specs()
    monetary_regimes = default_monetary_regimes()
    demo_regimes = default_demographic_regimes()

    # 1. Labor & Fiscal Transition across 3 speeds x 2 economies (OECD & Developing)
    transitions: list[dict[str, object]] = []
    transition_summaries: list[dict[str, object]] = []
    baseline_oecd_annual: list[dict] = []
    baseline_dev_annual: list[dict] = []

    for econ in ("OECD", "Developing"):
        for path in paths:
            res = simulate_labor_and_fiscal_transition(path, econ, lf_specs[econ])
            transitions.append(res)
            summary_row = {"economy": econ, "path": path.name, **res["summary"]}
            transition_summaries.append(summary_row)
            if path.name == "Baseline_Messy_Middle":
                if econ == "OECD":
                    baseline_oecd_annual = res["annual"]  # type: ignore[assignment]
                else:
                    baseline_dev_annual = res["annual"]  # type: ignore[assignment]

    # 2. Fisher Debt-Deflation & Asset Repricing on Baseline_Messy_Middle (OECD & Developing)
    debt_repricing: list[dict[str, object]] = []
    debt_summaries: list[dict[str, object]] = []
    for econ, ann in (("OECD", baseline_oecd_annual), ("Developing", baseline_dev_annual)):
        for mreg in monetary_regimes:
            d_res = simulate_debt_and_asset_repricing(ann, mreg)
            d_res["economy"] = econ
            debt_repricing.append(d_res)
            debt_summaries.append({"economy": econ, "monetary_regime": mreg.name, **d_res["summary"]})

    # 3. Age-Structured Global Demographics (2026–2101) across 4 regimes
    demographics: list[dict[str, object]] = []
    demo_summaries: list[dict[str, object]] = []
    for dreg in demo_regimes:
        dm = simulate_demographic_regime(dreg)
        demographics.append(dm)
        demo_summaries.append({"regime": dreg.name, **dm["summary"]})

    return {
        "transition_summaries": transition_summaries,
        "transitions": transitions,
        "debt_summaries": debt_summaries,
        "debt_repricing": debt_repricing,
        "demographic_summaries": demo_summaries,
        "demographics": demographics,
    }
