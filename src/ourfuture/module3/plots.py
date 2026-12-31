"""Publication-ready static figures (fig10–fig13) and interactive HTML explorer for Module 3."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

PALETTE = {
    "navy": "#1B365D",
    "teal": "#0E7C7B",
    "coral": "#D94E34",
    "amber": "#D9822B",
    "purple": "#5B4B9A",
    "emerald": "#0A8754",
    "slate": "#64748B",
    "bg": "#F8FAFC",
}


def _configure_mpl() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": PALETTE["bg"],
            "axes.edgecolor": "#CBD5E1",
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "-",
            "grid.linewidth": 0.7,
            "font.family": "DejaVu Sans",
            "font.size": 9.5,
            "axes.titlesize": 11.2,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.5,
        }
    )


def plot_messy_middle_unemployment(results: dict, out_path: Path) -> None:
    """Figure 10: Cognitive vs. Physical Displacement Humps & Transition Speeds (2026–2056)."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.4))

    # Panel A: OECD Baseline_Messy_Middle — Two-Wave Unemployment (Cognitive first, Physical second!)
    base_oecd = next(
        t for t in results["transitions"] if t["economy"] == "OECD" and t["path"] == "Baseline_Messy_Middle"
    )["annual"]
    yrs = [r["year"] for r in base_oecd]
    u_tot = [r["unemployment_total_pct"] for r in base_oecd]
    u_cog = [r["unemployment_cog_hump_pct"] for r in base_oecd]
    u_phys = [r["unemployment_phys_hump_pct"] for r in base_oecd]
    u_post = [r["post_work_non_employed_pct"] for r in base_oecd]

    ax1.fill_between(yrs, 0, u_cog, color=PALETTE["purple"], alpha=0.26, label="Wave 1: Cognitive Displacement Pool (%)")
    ax1.fill_between(yrs, u_cog, [c + p for c, p in zip(u_cog, u_phys)], color=PALETTE["amber"], alpha=0.32, label="Wave 2: Physical Robot Displacement Pool (%)")
    ax1.plot(yrs, u_tot, color=PALETTE["coral"], linewidth=2.5, label="Full Chess-Economy Absorption (frictional hump)")
    ax1.plot(yrs, u_post, color=PALETTE["navy"], linewidth=2.4, linestyle="--", label="Capped Chess Economy (25% cap → permanent post-work)")

    pk_idx = int(np.argmax(u_tot))
    ax1.annotate(
        f"Frictional Peak {u_tot[pk_idx]:.1f}% ({yrs[pk_idx]})",
        xy=(yrs[pk_idx], u_tot[pk_idx]),
        xytext=(yrs[pk_idx] - 11.5, u_tot[pk_idx] + 8.5),
        fontsize=8.2,
        fontweight="bold",
        color=PALETTE["coral"],
        arrowprops={"arrowstyle": "->", "color": PALETTE["coral"], "lw": 1.1},
    )
    ax1.annotate(
        f"Permanent Post-Work: {u_post[-1]:.1f}%",
        xy=(yrs[-1], u_post[-1]),
        xytext=(yrs[-1] - 10.2, u_post[-1] + 6.5),
        fontsize=8.2,
        fontweight="bold",
        color=PALETTE["navy"],
        arrowprops={"arrowstyle": "->", "color": PALETTE["navy"], "lw": 1.1},
    )
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Share of Labor Force (%)")
    ax1.set_ylim(0, max(max(u_tot), max(u_post)) * 1.24)
    ax1.set_title("A. OECD Messy Middle: Frictional Hump vs. Permanent Post-Work")
    ax1.legend(loc="upper left", fontsize=7.6)

    # Panel B: Compare all 3 speeds (OECD vs Developing Baseline)
    style_map = [
        ("OECD", "Fast_ASI_Fast_Robots", PALETTE["coral"], "-", "OECD Fast ASI + Fast Robots (1.0 yr)"),
        ("OECD", "Baseline_Messy_Middle", PALETTE["navy"], "-", "OECD Baseline Messy Middle (1.5 yr)"),
        ("OECD", "Slow_Constrained_Rollout", PALETTE["teal"], "--", "OECD Slow Constrained (2.5 yr)"),
        ("Developing", "Baseline_Messy_Middle", PALETTE["amber"], "-.", "Developing Baseline (lagged hardware)"),
    ]
    max_y2 = 0.0
    for econ, pname, col, ls, lbl in style_map:
        ann = next(t for t in results["transitions"] if t["economy"] == econ and t["path"] == pname)["annual"]
        vals = [r["unemployment_total_pct"] for r in ann]
        max_y2 = max(max_y2, max(vals))
        ax2.plot([r["year"] for r in ann], vals, color=col, linestyle=ls, linewidth=2.3, label=lbl)

    ax2.set_xlabel("Year")
    ax2.set_ylabel("Total Frictional Unemployment Rate (%)")
    ax2.set_ylim(0, max_y2 * 1.22)
    ax2.set_title("B. Faster Automation Spikes Shorter, Sharper Transition Crises")
    ax2.legend(loc="upper right", fontsize=8.0)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_fiscal_scissors(results: dict, out_path: Path) -> None:
    """Figure 11: Legacy Payroll-Tax Collapse vs. Proactive Capital/UBE Fiscal Reform."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.4))

    base_oecd = next(
        t for t in results["transitions"] if t["economy"] == "OECD" and t["path"] == "Baseline_Messy_Middle"
    )["annual"]
    base_dev = next(
        t for t in results["transitions"] if t["economy"] == "Developing" and t["path"] == "Baseline_Messy_Middle"
    )["annual"]
    yrs = [r["year"] for r in base_oecd]

    # Panel A: Legacy Tax Revenue (% GDP) vs Human Labor Share (% GDP)
    ax1.plot(yrs, [r["total_human_labor_share_pct"] for r in base_oecd], color=PALETTE["navy"], linewidth=2.4, label="OECD Human Labor Share (% GDP)")
    ax1.plot(yrs, [r["legacy_tax_rev_pct_gdp"] for r in base_oecd], color=PALETTE["coral"], linewidth=2.4, label="OECD Legacy Tax Revenue (% GDP)")
    ax1.plot(yrs, [r["total_human_labor_share_pct"] for r in base_dev], color=PALETTE["teal"], linestyle="--", linewidth=2.1, label="Developing Human Labor Share (% GDP)")
    ax1.plot(yrs, [r["legacy_tax_rev_pct_gdp"] for r in base_dev], color=PALETTE["amber"], linestyle="--", linewidth=2.1, label="Developing Legacy Tax Revenue (% GDP)")
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Percent of GDP (%)")
    ax1.set_ylim(0, 62)
    ax1.set_title("A. Payroll-Tax Base Erodes as Human Labor Share Drops")
    ax1.legend(loc="upper right", fontsize=8.0)

    # Panel B: Legacy Budget Balance (-deficit) vs. Reformed Capital/UBE Budget Balance (% GDP)
    oecd_leg_bal = [-r["legacy_fiscal_deficit_pct_gdp"] for r in base_oecd]
    oecd_ref_bal = [r["reformed_fiscal_surplus_pct_gdp"] for r in base_oecd]
    dev_leg_bal = [-r["legacy_fiscal_deficit_pct_gdp"] for r in base_dev]
    dev_ref_bal = [r["reformed_fiscal_surplus_pct_gdp"] for r in base_dev]

    ax2.axhline(0.0, color=PALETTE["slate"], linestyle=":", linewidth=1.2)
    ax2.plot(yrs, oecd_leg_bal, color=PALETTE["coral"], linewidth=2.5, label="OECD Legacy Tax System Balance (% GDP)")
    ax2.plot(yrs, oecd_ref_bal, color=PALETTE["emerald"], linewidth=2.5, label="OECD Capital/Rent Tax Reform Balance (% GDP)")
    ax2.plot(yrs, dev_leg_bal, color=PALETTE["amber"], linestyle="--", linewidth=2.1, label="Developing Legacy System Balance (% GDP)")
    ax2.plot(yrs, dev_ref_bal, color=PALETTE["teal"], linestyle="--", linewidth=2.1, label="Developing Capital/Rent Reform Balance (% GDP)")
    ax2.fill_between(yrs, oecd_leg_bal, 0, where=[v < 0 for v in oecd_leg_bal], color=PALETTE["coral"], alpha=0.14)
    ax2.set_xlabel("Year")
    ax2.set_ylabel("Fiscal Surplus (+) / Deficit (−) (% of GDP)")
    ax2.set_title("B. Fiscal Scissors: Legacy Deficit vs. Capital-Tax Modernization")
    ax2.legend(loc="center right", bbox_to_anchor=(0.99, 0.44), fontsize=7.9)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_debt_deflation_and_assets(results: dict, out_path: Path) -> None:
    """Figure 12: Fisher Debt-Deflation Mortgage Crisis vs. CPI/NGDP Targeting (OECD)."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.4))

    oecd_debt = {d["monetary_regime"]: d["annual"] for d in results["debt_repricing"] if d["economy"] == "OECD"}
    yrs = [r["year"] for r in oecd_debt["CPI_2pct_Target"]]

    # Panel A: Abundant-Land Mortgaged Home LTV (%) across 3 Monetary Regimes
    ax1.axhline(100.0, color=PALETTE["coral"], linestyle="--", linewidth=1.3, label="Underwater Threshold (LTV = 100%)")
    for mname, col, lbl in [
        ("Fixed_Money_Deflation", PALETTE["coral"], "Fixed Money Supply (Fisher Deflation)"),
        ("NGDP_5pct_Target", PALETTE["amber"], "NGDP +5%/yr Targeting"),
        ("CPI_2pct_Target", PALETTE["teal"], "Material CPI +2%/yr Targeting"),
    ]:
        ltvs = [r["rural_mortgage_ltv_pct"] for r in oecd_debt[mname]]
        ax1.plot(yrs, ltvs, color=col, linewidth=2.5, label=lbl)

    ax1.set_xlabel("Year")
    ax1.set_ylabel("Abundant-Land Mortgage Loan-to-Value (LTV, %)")
    ax1.set_ylim(0, max(r["rural_mortgage_ltv_pct"] for r in oecd_debt["Fixed_Money_Deflation"]) * 1.12)
    ax1.set_title("A. Deflation Drives Mortgaged Rural/Exurban Homes Underwater")
    ax1.legend(loc="upper left", fontsize=8.0)

    # Panel B: Household Net Worth & Renting Worker Income Bifurcation under CPI +2% Target
    cpi_obj = next(d for d in results["debt_repricing"] if d["economy"] == "OECD" and d["monetary_regime"] == "CPI_2pct_Target")
    cpi_rows = cpi_obj["annual"]
    init_eq = 1.0 - float(cpi_obj.get("initial_ltv", 0.80))
    ax2.plot(yrs, [r["prime_net_equity_idx"] / init_eq for r in cpi_rows], color=PALETTE["coral"], linewidth=2.6, label="Prime Urban Homeowner Equity (× 2026)")
    ax2.plot(yrs, [r["frontier_capital_wealth_idx"] for r in cpi_rows], color=PALETTE["purple"], linewidth=2.5, label="Diversified Capital Holder (× 2026)")
    ax2.plot(yrs, [r["rural_net_equity_idx"] / init_eq for r in cpi_rows], color=PALETTE["teal"], linewidth=2.4, label="Abundant-Land Homeowner Equity (× 2026)")
    ax2.plot(yrs, [r["renting_worker_wage_idx"] for r in cpi_rows], color=PALETTE["amber"], linestyle="--", linewidth=2.1, label="Renting Knowledge Worker Market Wage (× 2026)")
    ax2.axhline(1.0, color=PALETTE["slate"], linestyle=":", linewidth=1.1)
    ax2.set_xlabel("Year")
    ax2.set_ylabel("Real Net Worth Multiple vs. 2026 (= 1.0×)")
    ax2.set_title("B. Even Under Stable CPI, Balance Sheets Bifurcate Sharply")
    ax2.legend(loc="upper left", fontsize=8.1)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_global_demographics(results: dict, out_path: Path) -> None:
    """Figure 13: Four Post-Singularity Global Demographic Attractors (2026–2101)."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.4))

    demo_map = {d["regime"]: d["timeline"] for d in results["demographics"]}
    yrs = [r["year"] for r in demo_map["Baseline_AntiNatalist"]]

    styles = [
        ("Abundance_Pronatalist", PALETTE["emerald"], "-", "Pro-Natalist Abundance (TFR 2.25–2.5)"),
        ("Radical_Longevity_LEV", PALETTE["purple"], "-", "Radical Longevity / LEV (88% mort. drop)"),
        ("Cultural_Selection_TwoGroup", PALETTE["amber"], "--", "Cultural Selection (15% high-TFR subgroup)"),
        ("Baseline_AntiNatalist", PALETTE["coral"], "-", "Anti-Natalist Synthetic Subst. (TFR 1.1–1.9)"),
    ]

    for rname, col, ls, lbl in styles:
        tl = demo_map[rname]
        ax1.plot(yrs, [r["world_pop_billions"] for r in tl], color=col, linestyle=ls, linewidth=2.5, label=lbl)
        ax2.plot(yrs, [r["world_median_age"] for r in tl], color=col, linestyle=ls, linewidth=2.5, label=lbl)

    ax1.set_xlabel("Year")
    ax1.set_ylabel("World Population (Billions)")
    ax1.set_ylim(5.0, 14.0)
    ax1.set_title("A. World Population Trajectories (2026–2101, Leslie Cohorts)")
    ax1.legend(loc="upper left", fontsize=7.9)

    ax2.set_xlabel("Year")
    ax2.set_ylabel("Global Median Age (Years)")
    ax2.set_ylim(28, 72)
    ax2.set_title("B. Aging vs. Gerontocracy: LEV Approaches Median Age 60")
    ax2.legend(loc="upper left", fontsize=7.9)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def build_module3_interactive_dashboard(results: dict, out_path: Path) -> None:
    """Standalone interactive Plotly dashboard for Module 3."""
    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "OECD vs. Developing Frictional Unemployment (%)",
            "Legacy vs. Reformed Fiscal Balance (% of GDP)",
            "Abundant-Land Mortgage LTV Across Monetary Regimes (%)",
            "Global Population Scenarios to 2101 (Billions)",
        ),
        vertical_spacing=0.20,
        horizontal_spacing=0.12,
    )

    for econ, pname, col in [
        ("OECD", "Fast_ASI_Fast_Robots", PALETTE["coral"]),
        ("OECD", "Baseline_Messy_Middle", PALETTE["navy"]),
        ("Developing", "Baseline_Messy_Middle", PALETTE["amber"]),
    ]:
        ann = next(t for t in results["transitions"] if t["economy"] == econ and t["path"] == pname)["annual"]
        fig.add_trace(
            go.Scatter(x=[r["year"] for r in ann], y=[r["unemployment_total_pct"] for r in ann], name=f"{econ} {pname}", line={"color": col, "width": 2.4}),
            row=1, col=1,
        )

    base_oecd = next(t for t in results["transitions"] if t["economy"] == "OECD" and t["path"] == "Baseline_Messy_Middle")["annual"]
    fig.add_trace(go.Scatter(x=[r["year"] for r in base_oecd], y=[-r["legacy_fiscal_deficit_pct_gdp"] for r in base_oecd], name="OECD Legacy Balance", line={"color": PALETTE["coral"], "width": 2.4}), row=1, col=2)
    fig.add_trace(go.Scatter(x=[r["year"] for r in base_oecd], y=[r["reformed_fiscal_surplus_pct_gdp"] for r in base_oecd], name="OECD Capital-Tax Reform", line={"color": PALETTE["emerald"], "width": 2.4}), row=1, col=2)

    for mname, col in [("Fixed_Money_Deflation", PALETTE["coral"]), ("NGDP_5pct_Target", PALETTE["amber"]), ("CPI_2pct_Target", PALETTE["teal"])]:
        ann = next(d for d in results["debt_repricing"] if d["economy"] == "OECD" and d["monetary_regime"] == mname)["annual"]
        fig.add_trace(go.Scatter(x=[r["year"] for r in ann], y=[r["rural_mortgage_ltv_pct"] for r in ann], name=mname, line={"color": col, "width": 2.4}), row=2, col=1)

    for dreg, col in [
        ("Abundance_Pronatalist", PALETTE["emerald"]),
        ("Radical_Longevity_LEV", PALETTE["purple"]),
        ("Cultural_Selection_TwoGroup", PALETTE["amber"]),
        ("Baseline_AntiNatalist", PALETTE["coral"]),
    ]:
        tl = next(d for d in results["demographics"] if d["regime"] == dreg)["timeline"]
        fig.add_trace(go.Scatter(x=[r["year"] for r in tl], y=[r["world_pop_billions"] for r in tl], name=dreg, line={"color": col, "width": 2.4}), row=2, col=2)

    fig.update_layout(
        title="ourfuture — Module 3: Transition Dynamics & Global Demographics (2026–2101)",
        template="plotly_white",
        height=820,
        width=1180,
    )
    out_path.write_text(fig.to_html(include_plotlyjs="cdn", full_html=True), encoding="utf-8")


def generate_module3_plots(results: dict, figures_dir: Path, results_dir: Path) -> list[Path]:
    """Generate all 4 static Module 3 PNG figures and interactive HTML explorer."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)
    outputs = [
        figures_dir / "fig10_messy_middle_unemployment.png",
        figures_dir / "fig11_fiscal_scissors.png",
        figures_dir / "fig12_debt_deflation_and_assets.png",
        figures_dir / "fig13_global_demographics.png",
        results_dir / "module3_explorer.html",
    ]
    plot_messy_middle_unemployment(results, outputs[0])
    plot_fiscal_scissors(results, outputs[1])
    plot_debt_deflation_and_assets(results, outputs[2])
    plot_global_demographics(results, outputs[3])
    build_module3_interactive_dashboard(results, outputs[4])
    return outputs
