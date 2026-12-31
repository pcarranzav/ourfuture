"""Publication-ready static Matplotlib figures (fig14–fig17) and Plotly explorer for Module 4."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from ourfuture.module4.domestic_bargaining import default_domestic_params

PALETTE = {
    "navy": "#1D3557",
    "teal": "#0D9488",
    "coral": "#E0523C",
    "amber": "#D97706",
    "purple": "#5B4B8A",
    "emerald": "#059669",
    "slate": "#475569",
    "crimson": "#991B1B",
    "bg": "#FAFBFD",
}

REGIME_ORDER = [
    "Neo_Feudal_Coercion",
    "Bread_and_Circuses_Patronage",
    "Fragile_Annual_UBI",
    "Pre_Committed_UBE",
    "Period1_Disruptive_Conflict",
]
REGIME_COLORS = {
    "Neo_Feudal_Coercion": "#B91C1C",
    "Bread_and_Circuses_Patronage": "#D97706",
    "Fragile_Annual_UBI": "#0D9488",
    "Pre_Committed_UBE": "#059669",
    "Period1_Disruptive_Conflict": "#64748B",
}
REGIME_LABELS = {
    "Neo_Feudal_Coercion": "Neo-Feudal Coercion",
    "Bread_and_Circuses_Patronage": "Bread-and-Circuses Patronage",
    "Fragile_Annual_UBI": "Fragile Annual Tax-UBI",
    "Pre_Committed_UBE": "Pre-Committed Constitutional UBE",
    "Period1_Disruptive_Conflict": "Period-1 Disruptive Conflict",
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
            "font.size": 10,
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.8,
            "legend.frameon": True,
            "legend.facecolor": "white",
            "legend.edgecolor": "#CBD5E1",
        }
    )


def plot_domestic_phase_diagram(results: dict, out_path: Path) -> None:
    """Figure 14: Domestic Social-Contract SPE Phase Diagram (OECD & Developing)."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.5))

    cmap = ListedColormap([REGIME_COLORS[r] for r in REGIME_ORDER])
    idx_map = {r: i for i, r in enumerate(REGIME_ORDER)}

    for ax, econ, title in [
        (ax1, "OECD", "A. OECD Social-Contract Phase Diagram (SPE)"),
        (ax2, "Developing", "B. Developing Economy Phase Diagram (SPE)"),
    ]:
        pd = results["domestic_bargaining"]["phase_diagrams"][econ]
        kappas = pd["kappas"]
        c_secs = pd["c_secs"]
        mat = np.zeros((len(c_secs), len(kappas)), dtype=int)
        k_idx = {k: i for i, k in enumerate(kappas)}
        c_idx = {c: j for j, c in enumerate(c_secs)}
        for cell in pd["cells"]:
            mat[c_idx[cell["c_sec"]], k_idx[cell["kappa"]]] = idx_map.get(cell["regime"], 4)

        ax.imshow(
            mat,
            origin="lower",
            aspect="auto",
            cmap=cmap,
            vmin=0,
            vmax=len(REGIME_ORDER) - 1,
            extent=[min(kappas) - 0.01, max(kappas) + 0.01, min(c_secs) - 0.0075, max(c_secs) + 0.0075],
            alpha=0.88,
        )
        ax.grid(False)
        ax.set_xlabel("Institutional Commitment / Constitutional Depth κ (Fraction of Y₂)")
        ax.set_ylabel("All-In Coercion & Coup-Proofing Cost c_sec (Fraction of Y₂)")
        ax.set_title(title)

        # Annotate baseline points dynamically from default_domestic_params
        base_p = default_domestic_params(econ)
        base_k = base_p.institutional_commitment_kappa
        base_c = base_p.autonomous_security_cost_csec
        ax.scatter([base_k], [base_c], color="white", edgecolor="#0F172A", s=95, linewidth=1.8, zorder=5)
        ax.annotate(
            f"2026 {econ} Baseline",
            xy=(base_k, base_c),
            xytext=(base_k - 0.09, base_c + 0.042),
            color="white",
            fontweight="bold",
            fontsize=8.8,
            bbox={"boxstyle": "round,pad=0.25", "facecolor": "#0F172A", "alpha": 0.80, "edgecolor": "none"},
            arrowprops={"arrowstyle": "->", "color": "white", "lw": 1.3},
        )

    handles = [Patch(facecolor=REGIME_COLORS[r], label=REGIME_LABELS[r], alpha=0.88) for r in REGIME_ORDER]
    fig.legend(handles=handles, loc="lower center", ncol=5, bbox_to_anchor=(0.5, -0.04), fontsize=8.4)
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_state_capture_race(results: dict, out_path: Path) -> None:
    """Figure 15: Frontier AI Lab vs. Host State Equilibrium Across International Race Pressure."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.4))

    sc = results["state_capture"]
    b_curve = sc["baseline_curve"]
    e_curve = sc["velocity_equity_curve"]
    rhos = [r["rho_race"] for r in b_curve]

    # Panel A: State Payoff under Baseline Tax vs. Velocity-Preserving Equity Design
    ax1.plot(rhos, [r["state_payoff"] for r in b_curve], color=PALETTE["coral"], linewidth=2.6, label="Baseline Equilibrium: Host State Payoff")
    ax1.plot(rhos, [r["state_payoff"] for r in e_curve], color=PALETTE["emerald"], linewidth=2.6, linestyle="--", label="Velocity-Preserving Equity Stake: Host State Payoff")
    ax1.plot(rhos, [r["lab_payoff"] for r in b_curve], color=PALETTE["navy"], linewidth=2.2, label="Baseline Equilibrium: Frontier Lab Payoff")
    tip = sc["tipping_rho_baseline"]
    if tip is not None:
        ax1.axvline(tip, color=PALETTE["crimson"], linestyle=":", linewidth=1.8)
        ax1.annotate(
            f"Capture Tipping Point\nρ_race ≈ {tip:.2f}",
            xy=(tip, 72.0),
            xytext=(min(0.72, tip + 0.08), 54.0),
            fontsize=8.8,
            fontweight="bold",
            color=PALETTE["crimson"],
            arrowprops={"arrowstyle": "->", "color": PALETTE["crimson"], "lw": 1.3},
        )
    ax1.set_xlabel("International ASI Race Pressure (ρ_race: 0 = Treaty, 1 = Zero-Sum Race)")
    ax1.set_ylabel("Equilibrium Strategic Payoff (0–100 Scale)")
    ax1.set_ylim(45, 102)
    ax1.set_title("A. High Race Pressure Forces State-Fused National Champions")
    ax1.legend(loc="lower left", fontsize=8.0)

    # Panel B: Canonical Scenarios Comparison (Lab vs. State Payoff bars + outcome badge)
    canon = sc["canonical_scenarios"]
    order = [
        ("Low_Race_Treaty", "Low Race\n(ρ=0.15)"),
        ("Moderate_Rivalry", "Moderate\n(ρ=0.50)"),
        ("Existential_Superpower_Race", "Zero-Sum Race\n(ρ=0.88)"),
        ("High_Race_Velocity_Equity_Design", "High Race +\nVelocity Equity"),
    ]
    x = np.arange(len(order))
    w = 0.34
    lab_vals = [canon[k]["lab_payoff"] for k, _ in order]
    st_vals = [canon[k]["state_payoff"] for k, _ in order]

    ax2.bar(x - w / 2, lab_vals, w, color=PALETTE["navy"], label="Frontier Lab Equilibrium Payoff")
    ax2.bar(x + w / 2, st_vals, w, color=PALETTE["teal"], label="Host State Equilibrium Payoff")
    for idx, (k, _) in enumerate(order):
        lbl = "Constit. UBE" if "Cooperative" in canon[k]["outcome_label"] else "State-Fused\nSingleton"
        col = PALETTE["emerald"] if "Cooperative" in canon[k]["outcome_label"] else PALETTE["coral"]
        top_y = max(lab_vals[idx], st_vals[idx])
        ax2.text(idx, top_y + 2.2, lbl, ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=col)

    ax2.set_xticks(x)
    ax2.set_xticklabels([lbl for _, lbl in order])
    ax2.set_ylabel("Equilibrium Payoff (0–100 Scale)")
    ax2.set_ylim(0, 114)
    ax2.set_title("B. Velocity-Preserving Sovereign Equity Restores Cooperation")
    ax2.legend(loc="lower right", fontsize=8.2)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_geopolitics_3bloc(results: dict, out_path: Path) -> None:
    """Figure 16: 3-Bloc Global Material Welfare & Welfare Gap Across Trade Regimes."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.4))

    regs = results["geopolitics"]["regimes"]
    reg_order = [
        ("Open_Commodity_Diffusion", "Open Commodity\nDiffusion"),
        ("Bipolar_Tech_Bloc_Competition", "Bipolar Tech-Bloc\nCompetition"),
        ("Mercantilist_Export_Controls", "Mercantilist\nExport Controls"),
    ]
    rmap = {r["regime"]: r for r in regs}

    x = np.arange(len(reg_order))
    w = 0.24
    bloc_styles = [
        ("Frontier_Superpowers", PALETTE["navy"], "Frontier Superpowers (1.8B)"),
        ("Resource_Rich_States", PALETTE["teal"], "Resource-Rich States (1.9B)"),
        ("Labor_Abundant_Developing", PALETTE["amber"], "Labor-Abundant Dev. (4.5B)"),
    ]

    for b_idx, (bname, col, blbl) in enumerate(bloc_styles):
        vals = [
            next(b["oecd_standard_baskets_per_cap"] for b in rmap[rk]["blocs"] if b["bloc"] == bname)
            for rk, _ in reg_order
        ]
        bars = ax1.bar(x + (b_idx - 1) * w, vals, w, color=col, label=blbl)
        for bar, v in zip(bars, vals):
            ax1.text(bar.get_x() + bar.get_width() / 2, v + 0.25, f"{v:.1f}×", ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    ax1.axhline(1.0, color=PALETTE["coral"], linestyle="--", linewidth=1.2, label="1.0× Full OECD Material Basket")
    ax1.set_xticks(x)
    ax1.set_xticklabels([lbl for _, lbl in reg_order])
    ax1.set_ylabel("Broad Citizen Material Welfare (OECD Physical Baskets / Person)")
    ax1.set_ylim(0, 14.5)
    ax1.set_title("A. Real Living Standards Across Three Global Blocs (~2045)")
    ax1.legend(loc="upper right", fontsize=7.9)

    # Panel B: Labor-Abundant Developing Local Baskets vs. Frontier-to-Labor Gap Ratio
    labor_local = [rmap[rk]["labor_abundant_local_baskets"] for rk, _ in reg_order]
    gap_ratio = [rmap[rk]["frontier_to_labor_welfare_ratio"] for rk, _ in reg_order]

    bars_l = ax2.bar(x - 0.18, labor_local, 0.34, color=PALETTE["emerald"], label="Labor-Abundant Welfare (Local Subsistence Baskets)")
    ax2.set_ylabel("Labor-Abundant Local Subsistence Baskets (×)", color=PALETTE["emerald"])
    ax2.set_ylim(0, 3.8)
    for bar, v in zip(bars_l, labor_local):
        ax2.text(bar.get_x() + bar.get_width() / 2, v + 0.08, f"{v:.2f}×", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=PALETTE["emerald"])

    ax2_r = ax2.twinx()
    bars_g = ax2_r.bar(x + 0.18, gap_ratio, 0.34, color=PALETTE["coral"], alpha=0.85, label="Frontier / Labor-Abundant Welfare Ratio (×)")
    ax2_r.set_ylabel("Frontier / Labor-Abundant Welfare Gap Ratio (×)", color=PALETTE["coral"])
    ax2_r.set_ylim(0, 148)
    ax2_r.grid(False)
    for bar, v in zip(bars_g, gap_ratio):
        ax2_r.text(bar.get_x() + bar.get_width() / 2, v + 3.0, f"{v:.1f}×", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=PALETTE["coral"])

    ax2.set_xticks(x)
    ax2.set_xticklabels([lbl for _, lbl in reg_order])
    ax2.set_title("B. Mercantilism Cripples Non-Compute Nations; Bipolar Rivalry Cushions")
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_r.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=7.9)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_citizen_welfare_by_contract(results: dict, out_path: Path) -> None:
    """Figure 17: Citizen Material Welfare Across Domestic Contracts (OECD & Developing)."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.8, 5.2))

    canon = results["domestic_bargaining"]["canonical_scenarios"]
    contracts = [
        ("Constitutional_UBE", "Pre-Committed\nConstit. UBE", PALETTE["emerald"]),
        ("Fragile_UBI", "Fragile Annual\nTax-UBI", PALETTE["teal"]),
        ("Bread_and_Circuses", "Bread-and-Circuses\nPatronage", PALETTE["amber"]),
        ("Neo_Feudal_Coercion", "Neo-Feudal\nCoercion", PALETTE["crimson"]),
    ]

    for ax, prefix, unit_lbl, title in [
        (ax1, "OECD_", "OECD-Standard Material Baskets / Citizen", "A. OECD Citizen Welfare by Social Contract (Post-ASI)"),
        (ax2, "Developing_", "Developing Local Material Baskets / Citizen", "B. Developing Citizen Welfare by Social Contract"),
    ]:
        x = np.arange(len(contracts))
        vals = [canon[f"{prefix}{k}"]["citizen_p2_material_baskets"] for k, _, _ in contracts]
        shares = [canon[f"{prefix}{k}"]["p2_transfer_share_pct"] for k, _, _ in contracts]
        cols = [c for _, _, c in contracts]

        bars = ax.bar(x, vals, width=0.56, color=cols, alpha=0.90)
        for bar, v, sh in zip(bars, vals, shares):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                v + max(vals) * 0.025,
                f"{v:.1f}×\n({sh:.1f}% GDP)",
                ha="center",
                va="bottom",
                fontsize=8.3,
                fontweight="bold",
                bbox={"facecolor": PALETTE["bg"], "alpha": 0.85, "edgecolor": "none", "pad": 1.2},
            )
        ax.axhline(1.0, color=PALETTE["slate"], linestyle="--", linewidth=1.2, label="1.0× Material Subsistence Floor")
        ax.set_xticks(x)
        ax.set_xticklabels([lbl for _, lbl, _ in contracts])
        ax.set_ylabel(unit_lbl)
        ax.set_ylim(0, max(vals) * 1.24)
        ax.set_title(title)
        ax.legend(loc="upper right", fontsize=8.2)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def build_module4_interactive_dashboard(results: dict, out_path: Path) -> None:
    """Standalone interactive Plotly dashboard for Module 4."""
    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "OECD Citizen Material Welfare by Social Contract (Baskets)",
            "Frontier Lab vs. Host State Payoff vs. Race Pressure",
            "3-Bloc Welfare Across International Regimes (OECD Baskets)",
            "Labor-Abundant Developing Instability Index (0–1)",
        ),
        vertical_spacing=0.22,
        horizontal_spacing=0.12,
    )

    canon = results["domestic_bargaining"]["canonical_scenarios"]
    c_keys = ["OECD_Constitutional_UBE", "OECD_Fragile_UBI", "OECD_Bread_and_Circuses", "OECD_Neo_Feudal_Coercion"]
    fig.add_trace(
        go.Bar(
            x=["Constit. UBE", "Fragile UBI", "Patronage", "Coercion"],
            y=[canon[k]["citizen_p2_material_baskets"] for k in c_keys],
            marker_color=[PALETTE["emerald"], PALETTE["teal"], PALETTE["amber"], PALETTE["crimson"]],
            name="OECD Baskets",
        ),
        row=1,
        col=1,
    )

    sc = results["state_capture"]
    rhos = [r["rho_race"] for r in sc["baseline_curve"]]
    fig.add_trace(go.Scatter(x=rhos, y=[r["state_payoff"] for r in sc["baseline_curve"]], name="State (Baseline)", line={"color": PALETTE["coral"], "width": 2.4}), row=1, col=2)
    fig.add_trace(go.Scatter(x=rhos, y=[r["state_payoff"] for r in sc["velocity_equity_curve"]], name="State (Velocity Equity)", line={"color": PALETTE["emerald"], "width": 2.4, "dash": "dash"}), row=1, col=2)

    regs = results["geopolitics"]["regimes"]
    r_names = [r["regime"].replace("_", " ") for r in regs]
    for bname, col in [("Frontier_Superpowers", PALETTE["navy"]), ("Resource_Rich_States", PALETTE["teal"]), ("Labor_Abundant_Developing", PALETTE["amber"])]:
        fig.add_trace(
            go.Bar(
                x=r_names,
                y=[next(b["oecd_standard_baskets_per_cap"] for b in r["blocs"] if b["bloc"] == bname) for r in regs],
                name=bname.replace("_", " "),
                marker_color=col,
            ),
            row=2,
            col=1,
        )

    fig.add_trace(
        go.Bar(
            x=r_names,
            y=[r["labor_abundant_instability"] for r in regs],
            marker_color=[PALETTE["emerald"], PALETTE["amber"], PALETTE["crimson"]],
            name="Labor-Abundant Instability",
        ),
        row=2,
        col=2,
    )

    fig.update_layout(
        title="Module 4 Interactive Explorer: Game Theory, Social Contracts & Geopolitics",
        height=760,
        template="plotly_white",
        barmode="group",
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(out_path), include_plotlyjs="cdn")


def generate_all_module4_plots(results: dict, fig_dir: Path, results_dir: Path) -> list[Path]:
    """Generate all four static PNG figures and standalone HTML explorer for Module 4."""
    fig_dir.mkdir(parents=True, exist_ok=True)
    p14 = fig_dir / "fig14_domestic_phase_diagram.png"
    p15 = fig_dir / "fig15_lab_vs_state_capture.png"
    p16 = fig_dir / "fig16_geopolitics_3bloc.png"
    p17 = fig_dir / "fig17_citizen_welfare_contracts.png"
    p_html = results_dir / "module4_explorer.html"

    plot_domestic_phase_diagram(results, p14)
    plot_state_capture_race(results, p15)
    plot_geopolitics_3bloc(results, p16)
    plot_citizen_welfare_by_contract(results, p17)
    build_module4_interactive_dashboard(results, p_html)
    return [p14, p15, p16, p17, p_html]
