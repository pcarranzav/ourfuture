"""Publication-quality static figures and interactive HTML explorer for Module 2."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

PALETTE = {
    "navy": "#1B365D",
    "teal": "#008080",
    "amber": "#D97706",
    "coral": "#DC2626",
    "slate": "#64748B",
    "emerald": "#059669",
    "purple": "#7C3AED",
    "light_bg": "#F8FAFC",
}


def _configure_mpl() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": PALETTE["light_bg"],
            "axes.edgecolor": "#CBD5E1",
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linewidth": 0.8,
            "font.size": 10,
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "legend.frameon": True,
            "legend.facecolor": "white",
            "legend.edgecolor": "#CBD5E1",
        }
    )


def plot_factor_shares_and_sigma(results: dict, out_path: Path) -> None:
    """Figure 6: OECD vs. Developing factor income shares across Module 1 regimes + sigma sweep."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 5.6))

    # Panel A: Stacked factor income shares for OECD and Developing across 4 regimes
    prog = results["regime_progression_material_ces"]
    short = {
        "Baseline_2026": "2026",
        "Constrained_Transition": "Trans.",
        "Abundant_Solar_No_Fusion": "Solar",
        "Fusion_Post_Scarcity": "Fusion",
    }
    short_e = {"OECD": "OECD", "Developing": "Dev."}
    labels = [f"{short_e[r['economy']]}\n{short[r['shock']]}" for r in prog]
    x = np.arange(len(labels))

    labor = np.array([r["share_human_labor_total"] * 100 for r in prog])
    auto_cap = np.array([(r["share_ai_compute_capex"] + r["share_robot_capex"] + r["share_monopoly_rent"]) * 100 for r in prog])
    energy = np.array([r["share_energy_materials"] * 100 for r in prog])
    land = np.array([r["share_land_resources"] * 100 for r in prog])

    ax1.bar(x, labor, label="Human Labor (Cog + Phys)", color=PALETTE["teal"])
    ax1.bar(x, auto_cap, bottom=labor, label="AI + Robotics Capital & Markups", color=PALETTE["purple"])
    ax1.bar(x, energy, bottom=labor + auto_cap, label="Energy & Materials", color=PALETTE["amber"])
    ax1.bar(x, land, bottom=labor + auto_cap + energy, label="Fixed Land & Scarce Complements", color=PALETTE["coral"])

    ax1.axvline(3.5, color=PALETTE["navy"], linestyle="--", linewidth=1.2)
    ax1.text(1.5, 104, "OECD (Developed)", ha="center", fontweight="bold", color=PALETTE["navy"], fontsize=9.5)
    ax1.text(5.5, 104, "Developing (Global South)", ha="center", fontweight="bold", color=PALETTE["navy"], fontsize=9.5)

    for idx in range(len(labels)):
        if labor[idx] >= 4:
            ax1.text(idx, labor[idx] / 2, f"{labor[idx]:.0f}%", ha="center", va="center", color="white", fontsize=8.2, fontweight="bold")
        if land[idx] >= 16:
            ax1.text(idx, 100 - land[idx] / 2, f"{land[idx]:.0f}%", ha="center", va="center", color="white", fontsize=8.2, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=8.2)
    ax1.set_ylim(0, 113)
    ax1.set_ylabel("Share of Material-Sector Income (%)")
    ax1.set_title("A. Commoditized AI: Labor Share Collapses, Land Rents Surge")
    ax1.legend(loc="lower center", ncol=2, fontsize=7.8, bbox_to_anchor=(0.5, -0.24))

    # Panel B: Substitution elasticity (sigma) sweep on Human Labor Share & Real Cognitive Wage
    sweep_oecd = [r for r in results["sigma_sensitivity_abundant_solar"] if r["economy"] == "OECD"]
    sweep_dev = [r for r in results["sigma_sensitivity_abundant_solar"] if r["economy"] == "Developing"]

    x_sig = np.arange(len(sweep_oecd))
    sig_ticks = [
        "∞" if r.get("sigma_is_infinite") else f"{r['sigma_c']:.1f}"
        for r in sweep_oecd
    ]
    lab_oecd = [r["share_human_labor_total"] * 100 for r in sweep_oecd]
    lab_dev = [r["share_human_labor_total"] * 100 for r in sweep_dev]
    w_cog_oecd = [r["w_c_real_index"] * 100 for r in sweep_oecd]

    ax2.plot(x_sig, lab_oecd, "o-", color=PALETTE["navy"], linewidth=2.4, label="OECD Human Labor Share (% of Y_M)")
    ax2.plot(x_sig, lab_dev, "s-", color=PALETTE["emerald"], linewidth=2.4, label="Developing Human Labor Share (% of Y_M)")
    ax2.plot(x_sig, w_cog_oecd, "^--", color=PALETTE["coral"], linewidth=2.0, label="OECD Real Cognitive Wage (% of 2026)")

    ax2.axvline(4, color=PALETTE["purple"], linestyle=":", linewidth=1.2, alpha=0.7)
    ax2.text(4.08, 66, "ASI Baseline\n(5.0 / 3.5)", fontsize=7.6, color=PALETTE["purple"])
    ax2.axhline(100, color=PALETTE["slate"], linestyle=":", linewidth=1.1)
    ax2.text(len(x_sig) - 1, 102, "2026 Real Wage (=100%)", ha="right", fontsize=8.0, color=PALETTE["slate"])
    ax2.set_xticks(x_sig)
    ax2.set_xticklabels(sig_ticks)
    ax2.set_xlabel("Cognitive Elasticity of Substitution (σ_c; σ_p scaled alongside)")
    ax2.set_ylabel("Percentage (%)")
    ax2.set_ylim(0, max(115, max(w_cog_oecd) * 1.12))
    ax2.set_title("B. Substitutability Sweep to σ = ∞ (Abundant Solar, Commoditized)")
    ax2.legend(loc="upper right", fontsize=8.0)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_market_structure_rents(results: dict, out_path: Path) -> None:
    """Figure 7: Singleton vs. Oligopoly vs. Commoditized AI — output and where rents go."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.4))

    mc = results["market_structure_comparison"]
    oecd = [r for r in mc if r["economy"] == "OECD"]
    dev = [r for r in mc if r["economy"] == "Developing"]

    short_mkt = {
        "Commoditized_Multipolar": "Commoditized\n(1.1×)",
        "Oligopoly_Frontier_Labs": "API Oligopoly\n(2.5×)",
        "Oligopoly_Vertical_Conglomerates": "Vertical\nOligopoly",
        "Singleton_Monopoly": "API Singleton\n(10×)",
        "Singleton_Vertical_Buyout": "Buyout\nSingleton",
    }
    x = np.arange(len(oecd))
    w = 0.36

    # Panel A: Real Material Output Expansion (Y_M / Y_M,2026)
    y_oecd = [r["real_output_y_m"] for r in oecd]
    y_dev = [r["real_output_y_m"] for r in dev]

    ax1.bar(x - w / 2, y_oecd, width=w, label="OECD Output Multiple (× 2026)", color=PALETTE["navy"])
    ax1.bar(x + w / 2, y_dev, width=w, label="Developing Output Multiple (× 2026)", color=PALETTE["teal"])
    for i in range(len(x)):
        ax1.text(x[i] - w / 2, y_oecd[i] + 0.08, f"{y_oecd[i]:.2f}×", ha="center", fontsize=8.0, fontweight="bold")
        ax1.text(x[i] + w / 2, y_dev[i] + 0.08, f"{y_dev[i]:.2f}×", ha="center", fontsize=8.0, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels([short_mkt[r["market_structure"]] for r in oecd], fontsize=8.4)
    ax1.set_ylim(0, max(max(y_oecd), max(y_dev)) * 1.24)
    ax1.set_ylabel("Real Material Output Multiple vs. 2026 (Y_M / Y_M,0)")
    ax1.set_title("A. API Markups Suppress Output; Vertical Integration Restores It")
    ax1.legend(loc="upper right", fontsize=8.2)

    # Panel B: Where Material Income Accrues in OECD (API Markup vs. Vertical Buyout)
    y_pos = np.arange(len(oecd))
    frontier = np.array([r["share_frontier_balance_sheet"] * 100 for r in oecd])
    ext_land = np.array([r["share_external_land"] * 100 for r in oecd])
    ext_cap = np.array([r["share_external_cap_energy"] * 100 for r in oecd])
    labor = np.array([r["share_human_labor_total"] * 100 for r in oecd])

    ax2.barh(y_pos, frontier, label="Frontier AI / Conglomerate Balance Sheet", color=PALETTE["purple"])
    ax2.barh(y_pos, ext_land, left=frontier, label="External Fixed Land & Complements", color=PALETTE["coral"])
    ax2.barh(y_pos, ext_cap, left=frontier + ext_land, label="External Capital & Energy CapEx", color=PALETTE["amber"])
    ax2.barh(y_pos, labor, left=frontier + ext_land + ext_cap, label="Human Labor", color=PALETTE["teal"])

    for i in range(len(oecd)):
        if frontier[i] >= 6:
            ax2.text(frontier[i] / 2, i, f"{frontier[i]:.0f}%", ha="center", va="center", color="white", fontsize=8.2, fontweight="bold")
        if ext_land[i] >= 8:
            ax2.text(frontier[i] + ext_land[i] / 2, i, f"{ext_land[i]:.0f}%", ha="center", va="center", color="white", fontsize=8.2, fontweight="bold")
        gini_lf = oecd[i]["laissez_faire_gini"]
        ax2.text(101.2, i, f"Gini {gini_lf:.2f}", ha="left", va="center", fontsize=7.8, color=PALETTE["navy"], fontweight="bold")

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels([short_mkt[r["market_structure"]] for r in oecd], fontsize=8.4)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 117)
    ax2.set_xlabel("Share of OECD Material-Sector Income (%) + Laissez-Faire Gini")
    ax2.set_title("B. Rent-Shifting vs. Balance-Sheet Capture ('Eating the Economy')")
    ax2.legend(loc="lower center", ncol=2, fontsize=7.6, bbox_to_anchor=(0.46, -0.28))

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_bifurcation_and_chess_economy(results: dict, out_path: Path) -> None:
    """Figure 8: Price Bifurcation (Material vs Positional) and the Chess Economy wage lifeline."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.4))

    # Panel A: Positional Price Inflation P_P / P_M across Module 1 regimes (OECD vs Developing)
    ts_oecd = [r for r in results["three_sector_progression"] if r["economy"] == "OECD"]
    ts_dev = [r for r in results["three_sector_progression"] if r["economy"] == "Developing"]

    short_s = {
        "Baseline_2026": "2026\nBaseline",
        "Constrained_Transition": "Constrained\nTransition",
        "Abundant_Solar_No_Fusion": "Abundant\nSolar",
        "Fusion_Post_Scarcity": "Fusion\nPost-Scarcity",
    }
    x = np.arange(len(ts_oecd))
    pp_oecd = [r["positional_price_index_vs_material"] for r in ts_oecd]
    pp_dev = [r["positional_price_index_vs_material"] for r in ts_dev]
    ym_oecd = [1.0 / r["y_m_material_output"] for r in ts_oecd]

    ax1.plot(x, pp_oecd, "o-", color=PALETTE["coral"], linewidth=2.5, label="OECD Positional Price P_P / P_M")
    ax1.plot(x, pp_dev, "s-", color=PALETTE["amber"], linewidth=2.4, label="Developing Positional Price P_P / P_M")
    ax1.plot(x, ym_oecd, "^--", color=PALETTE["teal"], linewidth=2.2, label="Relative Material Cost (1 / Y_M, OECD)")

    for i in range(len(x)):
        if i == 0:
            ax1.text(x[i] + 0.08, pp_oecd[i] + 0.25, "1.0×", ha="left", fontsize=8.3, color=PALETTE["navy"], fontweight="bold")
        else:
            ax1.text(x[i], pp_oecd[i] + 0.22, f"{pp_oecd[i]:.1f}×", ha="center", fontsize=8.4, color=PALETTE["coral"], fontweight="bold")
            ym_y = ym_oecd[i] - 0.36 if i == 1 else ym_oecd[i] + 0.22
            ax1.text(x[i], ym_y, f"{ym_oecd[i]:.2f}×", ha="center", fontsize=8.1, color=PALETTE["teal"])

    ax1.set_xticks(x)
    ax1.set_xticklabels([short_s[r["shock"]] for r in ts_oecd])
    ax1.set_ylim(0, max(pp_oecd) * 1.18)
    ax1.set_ylabel("Price Index Relative to 2026 (= 1.0×)")
    ax1.set_title("A. Bifurcation (Oligopoly): Materials Deflate, Prime Land Surges")
    ax1.legend(loc="upper left", fontsize=8.2)

    # Panel B: Chess Economy sensitivity (beta_h sweep -> Total Human Labor Share & Real Wage)
    ch_oecd = [r for r in results["chess_economy_sweep"] if r["economy"] == "OECD"]
    ch_dev = [r for r in results["chess_economy_sweep"] if r["economy"] == "Developing"]

    bh = [r["beta_h"] * 100 for r in ch_oecd]
    tot_lab_oecd = [r["total_human_labor_share_gdp"] * 100 for r in ch_oecd]
    tot_lab_dev = [r["total_human_labor_share_gdp"] * 100 for r in ch_dev]
    wh_usd_oecd = [r["w_h_approx_usd_hr"] for r in ch_oecd]

    ax2.plot(bh, tot_lab_oecd, "o-", color=PALETTE["navy"], linewidth=2.5, label="OECD Total Human Share (% of GDP)")
    ax2.plot(bh, tot_lab_dev, "s-", color=PALETTE["emerald"], linewidth=2.4, label="Developing Total Human Share (% of GDP)")
    ax2.set_xlabel("Discretionary Spending on Authentic Human Services (β_H, %)")
    ax2.set_ylabel("Total Human Labor Share of 3-Sector GDP (%)")
    ax2.set_ylim(0, max(max(tot_lab_oecd), max(tot_lab_dev)) * 1.25)

    ax2_r = ax2.twinx()
    ax2_r.plot(bh, wh_usd_oecd, "^--", color=PALETTE["purple"], linewidth=2.1, label="OECD Chess-Economy Wage (2026 $/hr)")
    ax2_r.set_ylabel("OECD Chess-Economy Real Wage ($/hr)", color=PALETTE["purple"])
    ax2_r.tick_params(axis="y", labelcolor=PALETTE["purple"])
    ax2_r.grid(False)

    # Combined legend
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_r.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=8.0)
    ax2.set_title("B. 'Chess Economy' (Solar, Commoditized): Authenticity Wage Floor")

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_inequality_and_redistribution(results: dict, out_path: Path) -> None:
    """Figure 9: Gini inequality & Bottom 50% real material purchasing power across regimes."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.0, 5.6))

    dm = results["distribution_matrix"]
    # Filter Abundant_Solar_No_Fusion under Oligopoly + 2026 Baseline reference
    reg_order = [
        ("Baseline_2026", "Laissez_Faire", "Baseline_2026", "2026\nBaseline"),
        ("Abundant_Solar_No_Fusion", "Laissez_Faire", "Oligopoly_Frontier_Labs", "Solar\nLaissez-Faire"),
        ("Abundant_Solar_No_Fusion", "Patronage_Minimal_Transfer", "Oligopoly_Frontier_Labs", "Solar\nPatronage"),
        ("Abundant_Solar_No_Fusion", "Tax_Funded_UBI", "Oligopoly_Frontier_Labs", "Solar\nTax UBI"),
        ("Abundant_Solar_No_Fusion", "Universal_Basic_Equity_UBE", "Oligopoly_Frontier_Labs", "Solar\nUBE (35%)"),
    ]

    def pick(econ: str, shock: str, red: str, mkt: str) -> dict:
        return next(
            r for r in dm
            if r["economy"] == econ and r["shock"] == shock and r["redistribution"] == red and r["market_structure"] == mkt
        )

    oecd_rows = [pick("OECD", s, r, m) for s, r, m, _ in reg_order]
    dev_rows = [pick("Developing", s, r, m) for s, r, m, _ in reg_order]
    x_labels = [lbl for _, _, _, lbl in reg_order]
    x = np.arange(len(x_labels))
    w = 0.36

    # Panel A: Income Gini
    g_oecd = [r["gini"] for r in oecd_rows]
    g_dev = [r["gini"] for r in dev_rows]
    ax1.bar(x - w / 2, g_oecd, width=w, label="OECD Income Gini", color=PALETTE["navy"])
    ax1.bar(x + w / 2, g_dev, width=w, label="Developing Income Gini", color=PALETTE["coral"])
    for i in range(len(x)):
        ax1.text(x[i] - w / 2, g_oecd[i] + 0.015, f"{g_oecd[i]:.2f}", ha="center", fontsize=8.0, fontweight="bold")
        ax1.text(x[i] + w / 2, g_dev[i] + 0.015, f"{g_dev[i]:.2f}", ha="center", fontsize=8.0, fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels(x_labels, fontsize=8.4)
    ax1.set_ylim(0, 0.85)
    ax1.set_ylabel("Income Gini Coefficient (0 = Equal, 1 = Concentrated)")
    ax1.set_title("A. Gini Spikes Without Redistribution (Solar, Oligopoly)")
    ax1.legend(loc="upper right", fontsize=8.4)

    # Panel B: Bottom 50% Real Purchasing Power (OECD-Standard Material Baskets Covered)
    b_oecd = [r["bottom_50_oecd_baskets_covered"] for r in oecd_rows]
    b_dev = [r["bottom_50_oecd_baskets_covered"] for r in dev_rows]
    ax2.bar(x - w / 2, b_oecd, width=w, label="OECD Bottom 50% (OECD-Std Baskets)", color=PALETTE["teal"])
    ax2.bar(x + w / 2, b_dev, width=w, label="Developing Bottom 50% (OECD-Std Baskets)", color=PALETTE["amber"])
    ax2.axhline(1.0, color=PALETTE["coral"], linestyle="--", linewidth=1.3)
    ax2.annotate(
        "1.0× = Full OECD-Std Material Life",
        xy=(1.7, 1.0),
        xytext=(1.7, 3.4),
        ha="center",
        color=PALETTE["coral"],
        fontsize=8.0,
        arrowprops={"arrowstyle": "->", "color": PALETTE["coral"], "lw": 1.0},
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.9, "pad": 1.5},
    )

    for i in range(len(x)):
        ax2.text(x[i] - w / 2, b_oecd[i] + 0.15, f"{b_oecd[i]:.1f}×", ha="center", fontsize=8.0, fontweight="bold")
        ax2.text(x[i] + w / 2, b_dev[i] + 0.15, f"{b_dev[i]:.2f}×", ha="center", fontsize=8.0, fontweight="bold")

    ax2.set_xticks(x)
    ax2.set_xticklabels(x_labels, fontsize=8.4)
    ax2.set_ylim(0, max(b_oecd) * 1.18)
    ax2.set_ylabel("OECD-Standard Basic Material Baskets Covered per Capita")
    ax2.set_title("B. Bottom 50% Material Welfare (Solar, Oligopoly)")
    ax2.legend(loc="upper left", fontsize=8.2)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def build_module2_interactive_dashboard(results: dict, out_path: Path) -> None:
    """Create a standalone interactive Plotly HTML dashboard for Module 2."""
    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "Human Labor Share vs. Substitutability (σ_c)",
            "Market Structure: Real Output Multiple (× 2026)",
            "Positional Price Inflation (P_P / P_M)",
            "OECD Income Gini Across Redistribution Regimes",
        ),
        vertical_spacing=0.20,
        horizontal_spacing=0.12,
    )

    # 1. Sigma sweep (categorical labels so σ = ∞ renders cleanly)
    for econ, color in [("OECD", PALETTE["navy"]), ("Developing", PALETTE["emerald"])]:
        rows = [r for r in results["sigma_sensitivity_abundant_solar"] if r["economy"] == econ]
        fig.add_trace(
            go.Scatter(
                x=["∞" if r.get("sigma_is_infinite") else f"{r['sigma_c']:.1f}" for r in rows],
                y=[r["share_human_labor_total"] * 100 for r in rows],
                mode="lines+markers",
                name=f"{econ} Labor Share (%)",
                line={"color": color, "width": 2.5},
            ),
            row=1,
            col=1,
        )

    # 2. Market structure output
    for econ, color in [("OECD", PALETTE["navy"]), ("Developing", PALETTE["teal"])]:
        rows = [r for r in results["market_structure_comparison"] if r["economy"] == econ]
        fig.add_trace(
            go.Bar(
                x=[r["market_structure"] for r in rows],
                y=[r["real_output_y_m"] for r in rows],
                name=f"{econ} Output (×2026)",
                marker_color=color,
            ),
            row=1,
            col=2,
        )

    # 3. Positional price inflation
    for econ, color in [("OECD", PALETTE["coral"]), ("Developing", PALETTE["amber"])]:
        rows = [r for r in results["three_sector_progression"] if r["economy"] == econ]
        fig.add_trace(
            go.Scatter(
                x=[r["shock"] for r in rows],
                y=[r["positional_price_index_vs_material"] for r in rows],
                mode="lines+markers",
                name=f"{econ} Positional P_P/P_M",
                line={"color": color, "width": 2.5},
            ),
            row=2,
            col=1,
        )

    # 4. Gini across redistribution regimes (OECD Abundant Solar Oligopoly)
    dm = [
        r for r in results["distribution_matrix"]
        if r["economy"] == "OECD"
        and r["shock"] == "Abundant_Solar_No_Fusion"
        and r["market_structure"] == "Oligopoly_Frontier_Labs"
    ]
    fig.add_trace(
        go.Bar(
            x=[r["redistribution"] for r in dm],
            y=[r["gini"] for r in dm],
            name="OECD Gini (Abundant Solar)",
            marker_color=PALETTE["purple"],
        ),
        row=2,
        col=2,
    )

    fig.update_layout(
        title_text="ourfuture — Module 2: Macroeconomic Production, Prices & Capital Concentration",
        barmode="group",
        height=880,
        template="plotly_white",
    )
    fig.write_html(str(out_path), include_plotlyjs="cdn")


def generate_module2_plots(results: dict, figures_dir: Path, results_dir: Path) -> list[Path]:
    """Generate all Module 2 static PNG charts and interactive HTML dashboard."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    outputs = [
        figures_dir / "fig6_factor_shares_and_wages.png",
        figures_dir / "fig7_market_structure_rents.png",
        figures_dir / "fig8_price_bifurcation_and_chess_economy.png",
        figures_dir / "fig9_inequality_and_redistribution.png",
        results_dir / "module2_explorer.html",
    ]
    plot_factor_shares_and_sigma(results, outputs[0])
    plot_market_structure_rents(results, outputs[1])
    plot_bifurcation_and_chess_economy(results, outputs[2])
    plot_inequality_and_redistribution(results, outputs[3])
    build_module2_interactive_dashboard(results, outputs[4])
    return outputs
