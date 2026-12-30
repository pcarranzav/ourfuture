"""Publication-quality static figures and interactive HTML explorer for Module 1."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .compute import HUMAN_COGNITIVE_WAGE_GLOBAL_MEDIAN_USD_HR, HUMAN_COGNITIVE_WAGE_US_USD_HR
from .energy import CURRENT_GLOBAL_PRIMARY_POWER_TW, waste_heat_warming_k
from .robotics import HUMAN_PHYSICAL_WAGE_GLOBAL_MEDIAN_USD_HR, HUMAN_PHYSICAL_WAGE_US_USD_HR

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
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "legend.frameon": True,
            "legend.facecolor": "white",
            "legend.edgecolor": "#CBD5E1",
        }
    )


def plot_energy_and_waste_heat(results: dict, out_path: Path) -> None:
    """Figure 1: Itemized LCOE across energy regimes + planetary waste-heat ceiling."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    sources = results["energy_sources"]
    names = [s["name"].replace(" (", "\n(") for s in sources]
    y = np.arange(len(names))

    capex = np.array([s["capex_usd_per_kwh"] * 1000 for s in sources])
    om = np.array([(s["fixed_om_usd_per_kwh"] + s["variable_om_usd_per_kwh"]) * 1000 for s in sources])
    fuel = np.array([s["fuel_usd_per_kwh"] * 1000 for s in sources])
    grid = np.array([s["firming_grid_usd_per_kwh"] * 1000 for s in sources])

    ax1.barh(y, capex, label="CapEx (amortized)", color=PALETTE["navy"])
    ax1.barh(y, om, left=capex, label="Fixed + Variable O&M", color=PALETTE["teal"])
    ax1.barh(y, fuel, left=capex + om, label="Fuel", color=PALETTE["amber"])
    ax1.barh(y, grid, left=capex + om + fuel, label="Firming / Grid / Cooling", color=PALETTE["slate"])

    totals = capex + om + fuel + grid
    for idx, total in enumerate(totals):
        density = sources[idx]["avg_power_density_w_m2"]
        ax1.text(total + 1.5, idx, f"${total:.0f}/MWh\n({density:.0f} W/m²)", va="center", fontsize=8.5)

    ax1.set_yticks(y)
    ax1.set_yticklabels(names)
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(totals) * 1.32)
    ax1.set_xlabel("Levelized Cost of Firm Electricity ($/MWh, 2026 USD)")
    ax1.set_title("A. Energy Cost Floors Remain CapEx-Dominated")
    ax1.legend(loc="lower right", fontsize=8.5)

    # Panel B: Waste heat warming curve
    power_tw = np.logspace(1, 3.3, 200)
    warming = np.array([waste_heat_warming_k(p) for p in power_tw])
    ax2.plot(power_tw, warming, color=PALETTE["coral"], linewidth=2.5, label="Direct waste-heat ΔT")
    ax2.axvline(CURRENT_GLOBAL_PRIMARY_POWER_TW, color=PALETTE["navy"], linestyle="--", linewidth=1.4)
    ax2.text(
        CURRENT_GLOBAL_PRIMARY_POWER_TW * 1.12,
        2.5,
        f"2026 World\n(~{CURRENT_GLOBAL_PRIMARY_POWER_TW:.0f} TW)",
        color=PALETTE["navy"],
        fontsize=9,
    )

    tw_1k = results["waste_heat_ceilings"]["tw_for_1_0k"]
    tw_2k = results["waste_heat_ceilings"]["tw_for_2_0k"]
    ax2.axhline(1.0, color=PALETTE["amber"], linestyle=":", linewidth=1.4)
    ax2.scatter([tw_1k, tw_2k], [1.0, 2.0], color=PALETTE["coral"], zorder=5, s=45)
    ax2.annotate(
        f"+1.0°C ceiling\n~{tw_1k:.0f} TW (~{tw_1k/CURRENT_GLOBAL_PRIMARY_POWER_TW:.0f}× today)",
        xy=(tw_1k, 1.0),
        xytext=(tw_1k * 0.14, 1.35),
        arrowprops={"arrowstyle": "->", "color": PALETTE["coral"]},
        fontsize=9,
    )
    ax2.annotate(
        f"+2.0°C ceiling\n~{tw_2k:.0f} TW",
        xy=(tw_2k, 2.0),
        xytext=(tw_2k * 0.25, 2.35),
        arrowprops={"arrowstyle": "->", "color": PALETTE["coral"]},
        fontsize=9,
    )

    ax2.set_xscale("log")
    ax2.set_ylim(0, 3.2)
    ax2.set_xlabel("Non-Solar Global Thermal Power on Earth (TW, log scale)")
    ax2.set_ylabel("Equilibrium Global Warming from Waste Heat Alone (°C)")
    ax2.set_title("B. Earth's Planetary Waste-Heat 'Speed of Light'")
    ax2.legend(loc="upper left", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_labor_cost_floors(results: dict, out_path: Path) -> None:
    """Figure 2: Cognitive vs. Physical labor cost collapse (log scale)."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Panel A: Cognitive labor
    cog_labels = ["Human (US)", "Human (Global)"] + [
        c["name"].replace(" + ", "\n+ ") for c in results["compute_regimes"]
    ]
    cog_vals = [
        HUMAN_COGNITIVE_WAGE_US_USD_HR,
        HUMAN_COGNITIVE_WAGE_GLOBAL_MEDIAN_USD_HR,
    ] + [c["usd_per_human_cog_hour"] for c in results["compute_regimes"]]
    cog_colors = [PALETTE["coral"], PALETTE["amber"]] + [PALETTE["teal"]] * len(
        results["compute_regimes"]
    )

    y1 = np.arange(len(cog_labels))
    ax1.barh(y1, cog_vals, color=cog_colors)
    ax1.set_xscale("log")
    ax1.set_yticks(y1)
    ax1.set_yticklabels(cog_labels)
    ax1.invert_yaxis()
    ax1.set_xlim(1e-5, 400)
    for idx, val in enumerate(cog_vals):
        lbl = f"${val:.2f}/hr" if val >= 0.01 else f"${val:.5f}/hr"
        ax1.text(val * 1.25, idx, lbl, va="center", fontsize=8.5)
    ax1.set_xlabel("Cost per Human-Equivalent Cognitive Hour ($, log scale)")
    ax1.set_title("A. Cognitive Labor: Already 100×–100,000× Cheaper")

    # Panel B: Physical labor
    phys_labels = ["Human (US)", "Human (Global)"] + [
        r["name"].replace(" + ", "\n+ ") for r in results["robot_regimes"]
    ]
    phys_vals = [
        HUMAN_PHYSICAL_WAGE_US_USD_HR,
        HUMAN_PHYSICAL_WAGE_GLOBAL_MEDIAN_USD_HR,
    ] + [r["usd_per_human_equiv_hr"] for r in results["robot_regimes"]]
    phys_colors = [PALETTE["coral"], PALETTE["amber"]] + [PALETTE["navy"]] * len(
        results["robot_regimes"]
    )

    y2 = np.arange(len(phys_labels))
    ax2.barh(y2, phys_vals, color=phys_colors)
    ax2.set_xscale("log")
    ax2.set_yticks(y2)
    ax2.set_yticklabels(phys_labels)
    ax2.invert_yaxis()
    ax2.set_xlim(0.05, 150)
    for idx, val in enumerate(phys_vals):
        ax2.text(val * 1.18, idx, f"${val:.2f}/hr", va="center", fontsize=8.5)
    ax2.set_xlabel("Cost per Human-Equivalent Physical Hour ($, log scale)")
    ax2.set_title("B. Physical Labor: Converges to \\$0.20–\\$1.00/hr at Scale")

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_robotics_buildout_and_minerals(results: dict, out_path: Path) -> None:
    """Figure 3: Physical buildout lag and critical mineral bottlenecks."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2))

    series_meta = [
        ("fast_1_0yr", "Fast scaling (1.0 yr doubling)", PALETTE["emerald"]),
        ("baseline_1_5yr", "Baseline scaling (1.5 yr doubling)", PALETTE["navy"]),
        ("slow_2_5yr", "Constrained scaling (2.5 yr doubling)", PALETTE["amber"]),
    ]
    for key, label, color in series_meta:
        traj = results["robot_buildout"][key]
        years = [row["year"] for row in traj]
        fleet_millions = [row["active_fleet"] / 1e6 for row in traj]
        ax1.plot(years, fleet_millions, label=label, color=color, linewidth=2.4)

    ax1.axhline(1000, color=PALETTE["coral"], linestyle="--", linewidth=1.2)
    ax1.text(2027, 1040, "1 Billion Robots (~65% of global human work-hrs)", color=PALETTE["coral"], fontsize=8.5)
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Active General-Purpose Robot Fleet (Millions)")
    ax1.set_title("A. Physical Buildout Lag Creates a 5–15 Year Transition Gap")
    ax1.legend(loc="upper left", fontsize=8.5)

    # Panel B: Mineral demand for 200M robots/yr
    minerals = results["mineral_bottlenecks_200m_yr"]
    m_names = [m["mineral"] for m in minerals]
    m_pcts = [m["pct_of_current_global_supply"] for m in minerals]
    colors = [
        PALETTE["coral"] if p >= 100 else (PALETTE["amber"] if p >= 25 else PALETTE["teal"])
        for p in m_pcts
    ]

    y = np.arange(len(m_names))
    ax2.barh(y, m_pcts, color=colors)
    ax2.axvline(100, color=PALETTE["coral"], linestyle="--", linewidth=1.2)
    ax2.set_yticks(y)
    ax2.set_yticklabels(m_names)
    ax2.invert_yaxis()
    ax2.set_xlim(0, max(m_pcts) * 1.25)
    for idx, p in enumerate(m_pcts):
        ax2.text(p + 3, idx, f"{p:.1f}%", va="center", fontsize=9, fontweight="bold")
    ax2.set_xlabel("Demand for 200M Robots/yr (% of Current Global Annual Production)")
    ax2.set_title("B. Mineral Bottlenecks: Rare Earths & Li Force Substitution")

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_food_and_shelter(results: dict, out_path: Path) -> None:
    """Figure 4: Food photosynthesis limit vs. solar-to-food, and shelter structure vs. land."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

    # Panel A: Food people fed per hectare (excluding land-decoupled fusion outlier on same axis, or log)
    food = results["food_systems"]
    f_names = [f["name"].replace(" (", "\n(") for f in food]
    f_people = [f["people_fed_per_ha"] for f in food]
    f_colors = [
        PALETTE["slate"] if f["pathway"] == "photosynthesis" else PALETTE["emerald"]
        for f in food
    ]
    # Highlight C4 ceiling
    f_colors[3] = PALETTE["amber"]

    y1 = np.arange(len(f_names))
    ax1.barh(y1, f_people, color=f_colors)
    ax1.set_xscale("log")
    ax1.set_yticks(y1)
    ax1.set_yticklabels(f_names, fontsize=8.5)
    ax1.invert_yaxis()
    ax1.set_xlim(2, max(f_people) * 32)
    for idx, val in enumerate(f_people):
        cost = food[idx]["total_usd_per_person_day"]
        ax1.text(val * 1.18, idx, f"{val:,.0f} ppl/ha (${cost:.2f}/day)", va="center", fontsize=8.2)
    ax1.set_xlabel("People Fed per Hectare (3,000 kcal/day supply, log scale)")
    ax1.set_title("A. Food: Photosynthesis Ceiling vs. Year-Round Energy Shift")

    # Panel B: Shelter cost decomposition (Materials + Labor vs Positional Land)
    shelter = results["shelter_archetypes"]
    short_tier = {
        "Rural / New City": "Rural",
        "Suburban Metro": "Suburban",
        "Prime Urban Core": "Prime Urban",
    }
    s_labels = [
        f"{short_tier[s['location_tier']]}\n({'2026' if '2026' in s['regime'] else 'Robotic'})"
        for s in shelter
    ]
    x = np.arange(len(s_labels))
    mats = np.array([s["materials_usd"] / 1000 for s in shelter])
    labor = np.array([s["labor_soft_usd"] / 1000 for s in shelter])
    land = np.array([s["land_positional_usd"] / 1000 for s in shelter])

    ax2.bar(x, mats, label="Materials (reproducible)", color=PALETTE["teal"])
    ax2.bar(x, labor, bottom=mats, label="Labor & Soft Costs", color=PALETTE["amber"])
    ax2.bar(x, land, bottom=mats + labor, label="Positional Land (irreducible)", color=PALETTE["coral"])

    totals = mats + labor + land
    for idx, tot in enumerate(totals):
        land_pct = shelter[idx]["positional_land_share_pct"]
        ax2.text(idx, tot + 25, f"${tot:,.0f}k\n({land_pct:.0f}% land)", ha="center", fontsize=8)

    ax2.set_xticks(x)
    ax2.set_xticklabels(s_labels, fontsize=8.5)
    ax2.set_ylim(0, max(totals) * 1.30)
    ax2.set_ylabel("Upfront Cost per 100 m² Dwelling ($ Thousands, 2026 USD)")
    ax2.set_title("B. Shelter: Robotics Deflates Structure, Not Prime Land")
    ax2.legend(loc="upper left", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def build_interactive_dashboard(results: dict, out_path: Path) -> None:
    """Create a standalone interactive Plotly HTML dashboard for Module 1."""
    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "Firm Electricity Cost Floor ($/MWh)",
            "Human-Equivalent Labor Cost Floor ($/hr, log)",
            "Robot Fleet Scaling Trajectories (Millions)",
            "Shelter Cost: Reproducible Structure vs. Positional Land ($k)",
        ),
        vertical_spacing=0.18,
        horizontal_spacing=0.12,
    )

    # 1. Energy
    sources = results["energy_sources"]
    fig.add_trace(
        go.Bar(
            x=[s["name"] for s in sources],
            y=[s["capex_usd_per_kwh"] * 1000 for s in sources],
            name="Energy CapEx",
            marker_color=PALETTE["navy"],
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=[s["name"] for s in sources],
            y=[(s["total_usd_per_kwh"] - s["capex_usd_per_kwh"]) * 1000 for s in sources],
            name="Energy O&M + Fuel + Grid",
            marker_color=PALETTE["teal"],
        ),
        row=1,
        col=1,
    )

    # 2. Labor comparison across integrated scenarios
    scens = results["integrated_scenarios"]
    fig.add_trace(
        go.Bar(
            x=[s["scenario"] for s in scens],
            y=[s["cognitive_usd_per_human_hr"] for s in scens],
            name="AI Cognitive ($/hr)",
            marker_color=PALETTE["purple"],
        ),
        row=1,
        col=2,
    )
    fig.add_trace(
        go.Bar(
            x=[s["scenario"] for s in scens],
            y=[s["robot_usd_per_human_hr"] for s in scens],
            name="Robot Physical ($/hr)",
            marker_color=PALETTE["amber"],
        ),
        row=1,
        col=2,
    )
    fig.update_yaxes(type="log", row=1, col=2)

    # 3. Fleet buildout
    for key, label, color in [
        ("fast_1_0yr", "Fast (1.0 yr doubling)", PALETTE["emerald"]),
        ("baseline_1_5yr", "Baseline (1.5 yr doubling)", PALETTE["navy"]),
        ("slow_2_5yr", "Slow (2.5 yr doubling)", PALETTE["coral"]),
    ]:
        traj = results["robot_buildout"][key]
        fig.add_trace(
            go.Scatter(
                x=[r["year"] for r in traj],
                y=[r["active_fleet"] / 1e6 for r in traj],
                mode="lines",
                name=label,
                line={"color": color, "width": 2.5},
            ),
            row=2,
            col=1,
        )

    # 4. Shelter
    shelter = results["shelter_archetypes"]
    s_names = [s["name"] for s in shelter]
    fig.add_trace(
        go.Bar(
            x=s_names,
            y=[s["structure_usd"] / 1000 for s in shelter],
            name="Structure (Materials+Labor)",
            marker_color=PALETTE["teal"],
        ),
        row=2,
        col=2,
    )
    fig.add_trace(
        go.Bar(
            x=s_names,
            y=[s["land_positional_usd"] / 1000 for s in shelter],
            name="Positional Land",
            marker_color=PALETTE["coral"],
        ),
        row=2,
        col=2,
    )

    fig.update_layout(
        title_text="ourfuture — Module 1: Physical Cost Floors & Speed-of-Light Ceilings",
        barmode="group",
        height=850,
        template="plotly_white",
    )
    fig.write_html(str(out_path), include_plotlyjs="cdn")


def generate_all_plots(results: dict, figures_dir: Path, results_dir: Path) -> list[Path]:
    """Generate all static PNG figures and interactive HTML dashboard."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    outputs = [
        figures_dir / "fig1_energy_lcoe_and_waste_heat.png",
        figures_dir / "fig2_labor_cost_floors.png",
        figures_dir / "fig3_robotics_buildout_and_minerals.png",
        figures_dir / "fig4_food_and_shelter_ceilings.png",
        results_dir / "module1_explorer.html",
    ]
    plot_energy_and_waste_heat(results, outputs[0])
    plot_labor_cost_floors(results, outputs[1])
    plot_robotics_buildout_and_minerals(results, outputs[2])
    plot_food_and_shelter(results, outputs[3])
    build_interactive_dashboard(results, outputs[4])
    return outputs
