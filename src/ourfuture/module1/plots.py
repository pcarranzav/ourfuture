"""Publication-quality static figures and interactive HTML explorer for Module 1 (v1.2)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .compute import HUMAN_COGNITIVE_WAGE_GLOBAL_MEDIAN_USD_HR, HUMAN_COGNITIVE_WAGE_US_USD_HR
from .energy import (
    CURRENT_GLOBAL_PRIMARY_POWER_TW,
    solar_albedo_waste_heat_ratio,
    waste_heat_warming_k,
)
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
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "legend.frameon": True,
            "legend.facecolor": "white",
            "legend.edgecolor": "#CBD5E1",
        }
    )


def plot_energy_and_waste_heat(results: dict, out_path: Path) -> None:
    """Figure 1: Itemized LCOE across energy regimes + delivered TW_e waste-heat ceilings."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.8))

    sources = results["energy_sources"]
    names = [s["name"].replace(" (", "\n(") for s in sources]
    y = np.arange(len(names))

    capex = np.array([s["capex_usd_per_kwh"] * 1000 for s in sources])
    om = np.array([(s["fixed_om_usd_per_kwh"] + s["variable_om_usd_per_kwh"]) * 1000 for s in sources])
    fuel = np.array([s["fuel_usd_per_kwh"] * 1000 for s in sources])
    grid = np.array([s["firming_grid_usd_per_kwh"] * 1000 for s in sources])

    ax1.barh(y, capex, label="CapEx (amortized incl. IDC)", color=PALETTE["navy"])
    ax1.barh(y, om, left=capex, label="Fixed + Variable O&M", color=PALETTE["teal"])
    ax1.barh(y, fuel, left=capex + om, label="Fuel", color=PALETTE["amber"])
    ax1.barh(y, grid, left=capex + om + fuel, label="Firming / BESS / Grid", color=PALETTE["slate"])

    totals = capex + om + fuel + grid
    for idx, total in enumerate(totals):
        density = sources[idx]["avg_power_density_w_m2"]
        ax1.text(total + 1.5, idx, f"${total:.0f}/MWh\n({density:.0f} W/m²)", va="center", fontsize=8.3)

    ax1.set_yticks(y)
    ax1.set_yticklabels(names, fontsize=8.8)
    ax1.invert_yaxis()
    ax1.set_xlim(0, max(totals) * 1.35)
    ax1.set_xlabel("Levelized Cost of Electricity ($/MWh, 2026 USD)")
    ax1.set_title("A. Energy Cost Floors: CapEx & 24/7 Firming Dominate")
    ax1.legend(loc="lower right", fontsize=8.2)

    # Panel B: Warming vs DELIVERED ELECTRICAL POWER (TW_e) comparing D-T fusion, direct fusion, desert PV
    power_tw_e = np.logspace(0.8, 3.0, 200)
    dt_fusion_dt = np.array([waste_heat_warming_k(p / 0.38) for p in power_tw_e])
    direct_fusion_dt = np.array([waste_heat_warming_k(p / 0.60) for p in power_tw_e])
    desert_pv_ratio = solar_albedo_waste_heat_ratio(0.35, 0.10, 0.25)
    desert_pv_dt = np.array([waste_heat_warming_k(p * desert_pv_ratio) for p in power_tw_e])

    ax2.plot(power_tw_e, dt_fusion_dt, color=PALETTE["coral"], linewidth=2.4, label="D-T Fusion / Fission (38% eff., 2.63 W_th/W_e)")
    ax2.plot(power_tw_e, direct_fusion_dt, color=PALETTE["purple"], linewidth=2.2, linestyle="-.", label="Direct-Conv. Fusion (60% eff., 1.67 W_th/W_e)")
    ax2.plot(power_tw_e, desert_pv_dt, color=PALETTE["amber"], linewidth=2.4, label="Desert Solar PV Albedo (~1.0 W_th/W_e)")

    ax2.axhline(1.0, color=PALETTE["slate"], linestyle=":", linewidth=1.4)
    wh = results["waste_heat_ceilings"]
    tw_e_dt = wh["tw_e_for_1_0k_thermal_fusion_38pct"]
    tw_e_pv = wh["tw_e_for_1_0k_desert_solar_pv"]
    ax2.scatter([tw_e_dt, tw_e_pv], [1.0, 1.0], color=[PALETTE["coral"], PALETTE["amber"]], zorder=5, s=45)
    ax2.annotate(
        f"+1°C D-T Fusion:\n~{tw_e_dt:.0f} TW_e\n(630 TW_th)",
        xy=(tw_e_dt, 1.0),
        xytext=(tw_e_dt * 0.18, 1.45),
        arrowprops={"arrowstyle": "->", "color": PALETTE["coral"]},
        fontsize=8.5,
    )
    ax2.annotate(
        f"+1°C Desert PV:\n~{tw_e_pv:.0f} TW_e",
        xy=(tw_e_pv, 1.0),
        xytext=(tw_e_pv * 0.35, 0.35),
        arrowprops={"arrowstyle": "->", "color": PALETTE["amber"]},
        fontsize=8.5,
    )
    # 2026 global average electricity is ~3.5 TW_e (primary thermal ~19.5 TW_th)
    ax2.axvline(3.5, color=PALETTE["navy"], linestyle="--", linewidth=1.2)
    ax2.text(3.9, 2.35, f"2026 World Elec.\n(~3.5 TW_e; {CURRENT_GLOBAL_PRIMARY_POWER_TW:.0f} TW_th)", color=PALETTE["navy"], fontsize=8.2)

    ax2.set_xscale("log")
    ax2.set_xlim(3, 1200)
    ax2.set_ylim(0, 3.0)
    ax2.set_xlabel("Global Delivered Electrical Power on Earth (TW_e, log scale)")
    ax2.set_ylabel("Equilibrium Global Warming from Waste/Albedo Heat (°C)")
    ax2.set_title("B. Earth Waste-Heat Ceiling: TW_e Is 2.6× Tighter Than TW_th")
    ax2.legend(loc="upper left", fontsize=8.0)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_labor_cost_floors(results: dict, out_path: Path) -> None:
    """Figure 2: Cognitive vs. Physical labor cost collapse (log scale, visible Fusion bar)."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.5))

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
    ax1.set_xlim(1e-6, 600)
    for idx, val in enumerate(cog_vals):
        lbl = f"${val:.2f}/hr" if val >= 0.01 else f"${val:.5f}/hr"
        ax1.text(val * 1.35, idx, lbl, va="center", fontsize=8.5)
    ax1.set_xlabel("Marginal Cost per Human-Equiv. Cognitive Hour ($, log scale)")
    ax1.set_title("A. Cognitive Labor: Already 100×–100,000× Cheaper")

    # Panel B: Physical labor
    phys_labels = ["Human (US)", "Human (Global)"] + [
        r["name"].replace(" + ", "\n+ ").replace(" (", "\n(") for r in results["robot_regimes"]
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
    ax2.set_yticklabels(phys_labels, fontsize=8.8)
    ax2.invert_yaxis()
    ax2.set_xlim(0.05, 180)
    for idx, val in enumerate(phys_vals):
        ax2.text(val * 1.18, idx, f"${val:.2f}/hr", va="center", fontsize=8.5)
    ax2.set_xlabel("Cost per Human-Equiv. Physical Hour ($, log scale)")
    ax2.set_title("B. Physical Labor: Converges to \\$0.20–\\$1.00/hr at Scale")

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_robotics_buildout_and_minerals(results: dict, out_path: Path) -> None:
    """Figure 3: Exact cohort buildout trajectories + virgin ramp vs. recycled steady-state minerals."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.4))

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

    ax1.axhline(900, color=PALETTE["coral"], linestyle="--", linewidth=1.2)
    ax1.text(2026.5, 935, "~900M Robots ≈ 100% of global human physical work-hours", color=PALETTE["coral"], fontsize=8.4)
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Active General-Purpose Robot Fleet (Millions)")
    ax1.set_title("A. Cohort Buildout Lag Creates a 5–15 Year Transition Gap")
    ax1.legend(loc="upper left", fontsize=8.5)

    # Panel B: Virgin ramp vs steady-state recycled mineral demand (200M robots/yr)
    minerals = results["mineral_bottlenecks_200m_yr"]
    m_names = [m["mineral"] for m in minerals]
    ramp_pcts = [m["pct_of_current_global_supply_ramp"] for m in minerals]
    steady_pcts = [m["pct_of_current_global_supply_steady_recycled"] for m in minerals]

    y = np.arange(len(m_names))
    h = 0.36
    ax2.barh(y - h / 2, ramp_pcts, height=h, label="Virgin Ramp-Up Demand (no recycling)", color=PALETTE["coral"])
    ax2.barh(y + h / 2, steady_pcts, height=h, label="Steady-State Virgin (80–90% closed-loop recycling)", color=PALETTE["teal"])
    ax2.axvline(100, color=PALETTE["coral"], linestyle="--", linewidth=1.2)
    ax2.set_yticks(y)
    ax2.set_yticklabels(m_names, fontsize=8.8)
    ax2.invert_yaxis()
    ax2.set_xlim(0, max(ramp_pcts) * 1.28)
    for idx, (rp, sp) in enumerate(zip(ramp_pcts, steady_pcts)):
        ax2.text(rp + 2.5, idx - h / 2, f"{rp:.1f}%", va="center", fontsize=8.4, fontweight="bold")
        ax2.text(sp + 2.5, idx + h / 2, f"{sp:.1f}%", va="center", fontsize=8.2, color=PALETTE["teal"])
    ax2.set_xlabel("Demand at 200M Robots/yr (% of Current Global Annual Supply)")
    ax2.set_title("B. Minerals: Ramp Bottlenecks vs. Closed-Loop Steady State")
    ax2.legend(loc="lower right", fontsize=8.0)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_food_and_shelter(results: dict, out_path: Path) -> None:
    """Figure 4: Food photosynthesis limit vs. solar/fusion DAC fermentation; shelter structure vs. land."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.6))

    food = results["food_systems"]
    f_names = [f["name"].replace(" (", "\n(") for f in food]
    f_people = [f["people_fed_per_ha"] for f in food]
    f_colors = [
        PALETTE["slate"] if f["pathway"] == "photosynthesis" else PALETTE["emerald"]
        for f in food
    ]
    # Highlight Automated Open-Field (baseline human diet) in navy and C4 ceiling in amber
    f_colors[2] = PALETTE["navy"]
    f_colors[4] = PALETTE["amber"]

    y1 = np.arange(len(f_names))
    ax1.barh(y1, f_people, color=f_colors)
    ax1.set_xscale("log")
    ax1.set_yticks(y1)
    ax1.set_yticklabels(f_names, fontsize=8.5)
    ax1.invert_yaxis()
    ax1.set_xlim(2, max(f_people) * 38)
    for idx, val in enumerate(f_people):
        cost = food[idx]["total_usd_per_person_day"]
        ax1.text(val * 1.18, idx, f"{val:,.0f} ppl/ha (${cost:.2f}/day)", va="center", fontsize=8.2)
    ax1.set_xlabel("People Fed per Hectare (3,000 kcal/day supply, log scale)")
    ax1.set_title("A. Food: Photosynthesis Limit vs. Energy+DAC Fermentation")

    shelter = results["shelter_archetypes"]
    short_tier = {
        "Developing Rural": "Dev. Rural",
        "OECD Rural": "OECD Rural",
        "OECD Suburban": "Suburban",
        "Prime Urban Core": "Prime Urban",
    }
    s_labels = [
        f"{short_tier[s['location_tier']]}\n({'2026' if '2026' in s['regime'] else 'Robotic'})"
        for s in shelter
    ]
    x = np.arange(len(s_labels))
    mats = np.array([(s["materials_usd"] + s["site_utilities_usd"]) / 1000 for s in shelter])
    labor = np.array([s["labor_soft_usd"] / 1000 for s in shelter])
    land = np.array([s["land_positional_usd"] / 1000 for s in shelter])

    ax2.bar(x, mats, label="Materials + Site Utilities", color=PALETTE["teal"])
    ax2.bar(x, labor, bottom=mats, label="Labor & Soft Costs", color=PALETTE["amber"])
    ax2.bar(x, land, bottom=mats + labor, label="Positional Land (non-depreciating)", color=PALETTE["coral"])

    totals = mats + labor + land
    for idx, tot in enumerate(totals):
        land_pct = shelter[idx]["positional_land_share_pct"]
        ax2.text(idx, tot + 25, f"${tot:,.0f}k\n({land_pct:.1f}% land)", ha="center", fontsize=7.9)

    ax2.set_xticks(x)
    ax2.set_xticklabels(s_labels, fontsize=7.6)
    ax2.set_ylim(0, max(totals) * 1.30)
    ax2.set_ylabel("Upfront Cost per 100 m² Dwelling ($ Thousands, 2026 USD)")
    ax2.set_title("B. Shelter: Robotics Deflates Structure, Not Prime Land")
    ax2.legend(loc="upper left", fontsize=8.2)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_water_and_sensitivity(results: dict, out_path: Path) -> None:
    """Figure 5: Freshwater coastal SWRO vs. inland gravity ceiling + 2040s sensitivity bands."""
    _configure_mpl()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.4))

    # Panel A: Freshwater cost breakdown
    water = results["water_systems"]
    w_names = [w["name"].replace(" (", "\n(") for w in water]
    y = np.arange(len(w_names))
    energy = np.array([w["energy_usd_per_m3"] for w in water])
    capex = np.array([w["capex_usd_per_m3"] for w in water])
    om = np.array([w["om_usd_per_m3"] for w in water])

    ax1.barh(y, energy, label="Energy (SWRO + Gravity Lift + Friction)", color=PALETTE["amber"])
    ax1.barh(y, capex, left=energy, label="Plant + Pipeline CapEx", color=PALETTE["navy"])
    ax1.barh(y, om, left=energy + capex, label="Membranes / O&M / Brine", color=PALETTE["teal"])
    totals = energy + capex + om
    for idx, tot in enumerate(totals):
        kwh = water[idx]["total_kwh_per_m3"]
        ax1.text(tot + 0.03, idx, f"${tot:.2f}/m³\n({kwh:.1f} kWh/m³)", va="center", fontsize=8.3)

    ax1.set_yticks(y)
    ax1.set_yticklabels(w_names, fontsize=8.8)
    ax1.set_ylim(len(w_names) + 0.35, -0.6)
    ax1.set_xlim(0, max(totals) * 1.38)
    ax1.set_xlabel("Delivered Freshwater Cost ($/m³, 2026 USD)")
    ax1.set_title("A. Freshwater: Cheap on Coasts, Gravity-Bound Inland")
    ax1.legend(loc="lower right", fontsize=8.0)

    # Panel B: 2040s Sensitivity Bands (Optimistic / Baseline / Conservative)
    bands = results["sensitivity_bands_2040s"]
    scens = {r["scenario"]: r for r in results["integrated_scenarios"]}
    baseline_2026_basket = scens["Baseline_2026"]["basic_basket_per_person_usd_month"]
    dev_2026_basket = results["developing_world_2026_reference"]["basic_basket_per_person_usd_month"]

    labels = [
        "OECD-Std Basket\n($/person/mo)",
        "Solar+BESS Power\n($/MWh)",
        "Robot Labor\n($/100 hrs)",
        "Food Supply\n($/person/mo)",
    ]
    opt_vals = [
        bands["basic_basket_per_person_usd_month"]["optimistic"],
        bands["solar_bess_usd_per_kwh"]["optimistic"] * 1000.0,
        bands["robot_usd_per_human_hr"]["optimistic"] * 100.0,
        bands["food_usd_per_person_day"]["optimistic"] * 30.42,
    ]
    base_vals = [
        bands["basic_basket_per_person_usd_month"]["baseline"],
        bands["solar_bess_usd_per_kwh"]["baseline"] * 1000.0,
        bands["robot_usd_per_human_hr"]["baseline"] * 100.0,
        bands["food_usd_per_person_day"]["baseline"] * 30.42,
    ]
    cons_vals = [
        bands["basic_basket_per_person_usd_month"]["conservative"],
        bands["solar_bess_usd_per_kwh"]["conservative"] * 1000.0,
        bands["robot_usd_per_human_hr"]["conservative"] * 100.0,
        bands["food_usd_per_person_day"]["conservative"] * 30.42,
    ]

    y2 = np.arange(len(labels))
    for idx in range(len(labels)):
        ax2.plot([opt_vals[idx], cons_vals[idx]], [idx, idx], color=PALETTE["slate"], linewidth=4.0, zorder=2)
    ax2.scatter(opt_vals, y2, color=PALETTE["emerald"], s=85, zorder=4, label="Optimistic")
    ax2.scatter(base_vals, y2, color=PALETTE["navy"], s=95, zorder=5, label="Baseline (2040s Solar)")
    ax2.scatter(cons_vals, y2, color=PALETTE["coral"], s=85, zorder=4, label="Conservative")

    for idx in range(len(labels)):
        ax2.text(
            cons_vals[idx] + 14,
            idx,
            f"\\${opt_vals[idx]:.0f}–\\${cons_vals[idx]:.0f}",
            va="center",
            fontsize=8.5,
        )

    ax2.axvline(baseline_2026_basket, color=PALETTE["coral"], linestyle="--", linewidth=1.2)
    ax2.text(baseline_2026_basket - 14, 2.55, f"2026 OECD-Std\n(${baseline_2026_basket:.0f}/mo)", ha="right", color=PALETTE["coral"], fontsize=8.0)
    ax2.axvline(dev_2026_basket, color=PALETTE["purple"], linestyle=":", linewidth=1.4)
    ax2.text(dev_2026_basket + 12, 1.38, f"2026 Dev. World\nSubsistence (${dev_2026_basket:.0f}/mo)", ha="left", color=PALETTE["purple"], fontsize=7.9)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(labels, fontsize=8.8)
    ax2.invert_yaxis()
    ax2.set_xlim(0, max(max(cons_vals), baseline_2026_basket) * 1.18)
    ax2.set_xlabel("2026 USD (Units Shown per Row)")
    ax2.set_title("B. 2040s Sensitivity Bands (No-Fusion Regime)")
    ax2.legend(loc="lower right", fontsize=8.2)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def build_interactive_dashboard(results: dict, out_path: Path) -> None:
    """Create an interactive Plotly HTML dashboard with proper stacked bars for cost breakdowns."""
    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "Electricity Cost Breakdown ($/MWh, stacked)",
            "Human-Equivalent Labor Cost Floor ($/hr, log)",
            "Robot Fleet Scaling Trajectories (Millions, Cohort ODE)",
            "Shelter Cost: Structure vs. Positional Land ($k, stacked)",
        ),
        vertical_spacing=0.20,
        horizontal_spacing=0.12,
    )

    # 1. Energy (stacked via offsetgroup)
    sources = results["energy_sources"]
    fig.add_trace(
        go.Bar(
            x=[s["name"] for s in sources],
            y=[s["capex_usd_per_kwh"] * 1000 for s in sources],
            name="Energy CapEx",
            marker_color=PALETTE["navy"],
            offsetgroup="energy",
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=[s["name"] for s in sources],
            y=[(s["total_usd_per_kwh"] - s["capex_usd_per_kwh"]) * 1000 for s in sources],
            name="Energy O&M + Fuel + Firming",
            marker_color=PALETTE["teal"],
            offsetgroup="energy",
            base=[s["capex_usd_per_kwh"] * 1000 for s in sources],
        ),
        row=1,
        col=1,
    )

    # 2. Labor comparison across integrated scenarios (grouped)
    scens = results["integrated_scenarios"]
    fig.add_trace(
        go.Bar(
            x=[s["scenario"] for s in scens],
            y=[s["cognitive_usd_per_human_hr"] for s in scens],
            name="AI Cognitive ($/hr)",
            marker_color=PALETTE["purple"],
            offsetgroup="cog",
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
            offsetgroup="phys",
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

    # 4. Shelter (stacked via explicit base)
    shelter = results["shelter_archetypes"]
    s_names = [s["name"] for s in shelter]
    struct_k = [s["structure_usd"] / 1000 for s in shelter]
    land_k = [s["land_positional_usd"] / 1000 for s in shelter]
    fig.add_trace(
        go.Bar(
            x=s_names,
            y=struct_k,
            name="Structure + Utilities",
            marker_color=PALETTE["teal"],
            offsetgroup="shelter",
        ),
        row=2,
        col=2,
    )
    fig.add_trace(
        go.Bar(
            x=s_names,
            y=land_k,
            name="Positional Land",
            marker_color=PALETTE["coral"],
            offsetgroup="shelter",
            base=struct_k,
        ),
        row=2,
        col=2,
    )

    fig.update_layout(
        title_text="ourfuture — Module 1 (v1.2): Physical Cost Floors & Speed-of-Light Ceilings",
        barmode="group",
        height=880,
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
        figures_dir / "fig5_water_and_sensitivity.png",
        results_dir / "module1_explorer.html",
    ]
    plot_energy_and_waste_heat(results, outputs[0])
    plot_labor_cost_floors(results, outputs[1])
    plot_robotics_buildout_and_minerals(results, outputs[2])
    plot_food_and_shelter(results, outputs[3])
    plot_water_and_sensitivity(results, outputs[4])
    build_interactive_dashboard(results, outputs[5])
    return outputs
