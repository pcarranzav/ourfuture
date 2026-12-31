"""Dynamic labor reallocation, frictional unemployment, and fiscal scissors (2026–2056).

Couples `trajectories.py` into Module 2's exact nested CES + 3-sector equilibrium each year,
adding Mortensen-Pissarides occupational reallocation friction (workers displaced from Material
tasks cannot teleport instantaneously into the Chess Economy H) and legacy payroll-tax fiscal
accounting (showing the budget crunch before legislatures modernize tax codes to capital/UBE).

See docs/decisions-and-assumptions.md entries A-022 and A-023.
"""

from __future__ import annotations

from dataclasses import dataclass

from ourfuture.module2.bifurcation import solve_three_sector_equilibrium
from ourfuture.module2.distribution import default_wealth_profiles
from ourfuture.module2.production import default_economy_specs
from ourfuture.module2.scenarios import default_bifurcation_specs

from .trajectories import TransitionPathSpec, build_annual_trajectory


@dataclass(frozen=True)
class LaborAndFiscalSpec:
    """Labor-market friction and legacy fiscal parameters for an economy."""

    economy: str
    natural_unemployment_rate: float  # Baseline frictional unemployment (e.g., 4.5% OECD)
    reallocation_speed_yr: float  # Fraction of displaced pool matched into H per year (gamma)
    legacy_labor_tax_rate: float  # Effective payroll + income tax on human labor share
    legacy_capital_tax_rate: float  # Effective tax on capital, land, and monopoly rents
    baseline_non_transfer_spend_gdp_share: float  # Core public services (health, defense, infra)
    unemployment_transfer_usd_yr: float  # Automatic stabilizer benefit per unemployed worker (2026 USD)
    reformed_capital_tax_rate: float  # Proactive capital/land/UBE fiscal reform rate (e.g., 32%)
    chess_absorption_cap: float = 0.25  # Max viable paid Chess-Economy workforce share under Superstar/Post-Work cap


def default_labor_fiscal_specs() -> dict[str, LaborAndFiscalSpec]:
    """Calibrated OECD vs. Developing labor-friction and fiscal baselines."""
    return {
        "OECD": LaborAndFiscalSpec(
            economy="OECD",
            natural_unemployment_rate=0.045,
            reallocation_speed_yr=0.22,  # ~4.5 yr mean occupational retraining/absorption duration (half-life ~2.8 yr)
            legacy_labor_tax_rate=0.34,  # Payroll + personal income tax (~34% avg OECD wedge)
            legacy_capital_tax_rate=0.16,  # Effective corporate + capital gains + property tax
            baseline_non_transfer_spend_gdp_share=0.25,  # Balanced near 2026 baseline (~25% GDP)
            unemployment_transfer_usd_yr=18_000.0,
            reformed_capital_tax_rate=0.32,  # Capital/land/monopoly tax funding transition & UBI/UBE
            chess_absorption_cap=0.25,  # Superstar/winner-take-all & reservation-wage cap on viable H jobs
        ),
        "Developing": LaborAndFiscalSpec(
            economy="Developing",
            natural_unemployment_rate=0.065,
            reallocation_speed_yr=0.17,  # Higher retraining/informal-sector friction
            legacy_labor_tax_rate=0.16,
            legacy_capital_tax_rate=0.10,
            baseline_non_transfer_spend_gdp_share=0.13,
            unemployment_transfer_usd_yr=2_400.0,
            reformed_capital_tax_rate=0.25,
            chess_absorption_cap=0.30,  # Slightly larger informal/local human-service absorption cap
        ),
    }


def simulate_labor_and_fiscal_transition(
    path: TransitionPathSpec,
    economy: str,
    lf_spec: LaborAndFiscalSpec | None = None,
) -> dict[str, object]:
    """Simulate annual 2026–2056 wages, frictional unemployment, and fiscal balances."""
    econs = default_economy_specs()
    bifs = default_bifurcation_specs()
    profiles = default_wealth_profiles()
    spec = lf_spec if lf_spec is not None else default_labor_fiscal_specs()[economy]

    econ = econs[economy]
    bif = bifs[economy]
    profile = profiles[economy]

    traj = build_annual_trajectory(path, economy)

    # Anchor 2026 baseline 3-sector GDP for constant-2026-USD per-capita conversion
    ts_2026 = solve_three_sector_equilibrium(econ, traj[0]["shock"], bif)
    base_gdp_m = float(ts_2026["total_gdp_in_material_units"])
    usd_per_m_unit = profile.baseline_gdp_per_capita_usd / base_gdp_m

    # Initial 2026 workforce shares (cognitive M, physical M, Chess H) summing to 1.0
    l_c_inc0 = econ.alpha_c * econ.omega_c
    l_p_inc0 = econ.alpha_f * econ.omega_p
    h_c0 = l_c_inc0 / econ.baseline_cog_wage_usd_hr
    h_p0 = l_p_inc0 / econ.baseline_phys_wage_usd_hr
    h_h0 = float(ts_2026["chess_workforce_share"]) / (1.0 - float(ts_2026["chess_workforce_share"])) * (h_c0 + h_p0)
    h_tot = h_c0 + h_p0 + h_h0
    base_cog_share = h_c0 / h_tot
    base_phys_share = h_p0 / h_tot

    # Dynamic state variables: actual employed sectoral shares (emp_cog, emp_phys) and frictional search pools
    u_cog_pool = 0.0  # Displaced cognitive workers currently searching/retraining (fraction of total LF)
    u_phys_pool = 0.0  # Displaced physical workers currently searching/retraining (fraction of total LF)
    emp_cog = base_cog_share
    emp_phys = base_phys_share
    # Capped Superstar / Post-Work regime: tracks actual paid Chess-Economy H stock capped at `chess_absorption_cap`
    base_h_share = max(0.0, 1.0 - base_cog_share - base_phys_share)
    emp_h_capped = min(spec.chess_absorption_cap, base_h_share)

    # Real baseline public non-transfer spend per capita in 2026 USD (scales partially with real GDP)
    base_public_spend_usd = spec.baseline_non_transfer_spend_gdp_share * profile.baseline_gdp_per_capita_usd

    annual_rows: list[dict[str, float | int | str]] = []

    for step in traj:
        yr = int(step["year"])
        shock = step["shock"]
        ts = solve_three_sector_equilibrium(econ, shock, bif)

        # Equilibrium workforce shares required in Material cognitive & physical nests
        req_cog = base_cog_share * float(ts["cog_m_workforce_share_of_2026"])
        req_phys = base_phys_share * float(ts["phys_m_workforce_share_of_2026"])

        # Symmetric frictional adjustment:
        # - Upward labor demand absorbs gradually at `reallocation_speed_yr` (drawing from u_cog_pool first)
        # - Downward demand below actual employed stock flows into the corresponding search pool (no double-counting!)
        if yr == 2026:
            u_cog_pool = 0.0
            u_phys_pool = 0.0
            emp_cog = req_cog
            emp_phys = req_phys
            emp_h_capped = min(spec.chess_absorption_cap, base_h_share)
        else:
            # 1. Existing search pools match into Chess Economy H at rate `reallocation_speed_yr`
            u_cog_pool *= 1.0 - spec.reallocation_speed_yr
            u_phys_pool *= 1.0 - spec.reallocation_speed_yr

            # 2. Cognitive sector adjustment
            if req_cog < emp_cog:
                inflow_cog = emp_cog - req_cog
                u_cog_pool += inflow_cog
                emp_cog = req_cog
            else:
                hire_cog = spec.reallocation_speed_yr * (req_cog - emp_cog)
                absorbed_from_u = min(u_cog_pool, hire_cog)
                u_cog_pool -= absorbed_from_u
                emp_cog += hire_cog

            # 3. Physical sector adjustment (Wave 1 blue-collar boom draws smoothly; Wave 2 unwinds only actual emp_phys)
            if req_phys < emp_phys:
                inflow_phys = emp_phys - req_phys
                u_phys_pool += inflow_phys
                emp_phys = req_phys
            else:
                hire_phys = spec.reallocation_speed_yr * (req_phys - emp_phys)
                absorbed_from_cog = min(u_cog_pool, hire_phys)
                u_cog_pool -= absorbed_from_cog
                emp_phys += hire_phys

            u_cog_pool = max(0.0, u_cog_pool)
            u_phys_pool = max(0.0, u_phys_pool)

            # 4. Capped Superstar / Permanent Post-Work Chess-Economy absorption:
            #    Displaced workers can only fill H gradually up to `chess_absorption_cap`; the remainder
            #    plateau permanently in structural non-employment / post-work (or voluntary UBI exit).
            target_h_capped = min(spec.chess_absorption_cap, max(base_h_share, 1.0 - emp_cog - emp_phys))
            emp_h_capped += spec.reallocation_speed_yr * (target_h_capped - emp_h_capped)
            emp_h_capped = min(spec.chess_absorption_cap, max(0.0, emp_h_capped))

        # Total frictional unemployment under Full Chess Absorption (capped <= 0.65)
        u_trans_total = u_cog_pool + u_phys_pool
        u_total = min(0.65, spec.natural_unemployment_rate + u_trans_total)

        # Total structural non-employment / post-work under Capped Superstar Chess Economy.
        # Exact 100% labor-force conservation: material_employed + chess_employed_capped + post_work == 100.0%
        mat_emp_share = min(1.0, max(0.0, emp_cog + emp_phys))
        emp_h_actual = min(emp_h_capped, max(0.0, 1.0 - mat_emp_share - spec.natural_unemployment_rate))
        u_capped_total = max(spec.natural_unemployment_rate, 1.0 - mat_emp_share - emp_h_actual)
        emp_h_capped = emp_h_actual

        # Real 3-sector GDP per capita (constant 2026 Material-good USD)
        gdp_m = float(ts["total_gdp_in_material_units"])
        gdp_usd = gdp_m * usd_per_m_unit
        labor_share_gdp = float(ts["total_human_labor_share_gdp"])
        capital_land_mon_share_gdp = 1.0 - labor_share_gdp

        # Legacy fiscal system: taxes labor heavily, capital lightly; pays automatic stabilizers
        rev_legacy_labor_usd = spec.legacy_labor_tax_rate * labor_share_gdp * gdp_usd
        rev_legacy_cap_usd = spec.legacy_capital_tax_rate * capital_land_mon_share_gdp * gdp_usd
        rev_legacy_total_usd = rev_legacy_labor_usd + rev_legacy_cap_usd

        # Public non-transfer spending suffers Baumol's cost disease (healthcare, pensions,
        # defense, infrastructure track total economic scale with 0.88 elasticity wrt real GDP!)
        public_core_spend_usd = base_public_spend_usd * ((gdp_usd / profile.baseline_gdp_per_capita_usd) ** 0.88)
        # Automatic stabilizer transfers scale with unemployment & real GDP per capita (0.50 LF-to-pop ratio)
        lf_ratio = 0.50
        gdp_scale_trans = (gdp_usd / profile.baseline_gdp_per_capita_usd) ** 0.40
        transfer_spend_usd = lf_ratio * u_total * spec.unemployment_transfer_usd_yr * gdp_scale_trans
        total_legacy_spend_usd = public_core_spend_usd + transfer_spend_usd

        # Capped Post-Work fiscal burden (higher permanent transfer rolls under structural non-employment)
        transfer_spend_capped_usd = lf_ratio * u_capped_total * spec.unemployment_transfer_usd_yr * gdp_scale_trans
        total_capped_spend_usd = public_core_spend_usd + transfer_spend_capped_usd

        # Exact fiscal balance identity: deficit_usd = total_spend - total_revenue (positive = deficit!)
        legacy_deficit_usd = total_legacy_spend_usd - rev_legacy_total_usd
        legacy_deficit_pct_gdp = (legacy_deficit_usd / gdp_usd) * 100.0
        legacy_rev_pct_gdp = (rev_legacy_total_usd / gdp_usd) * 100.0
        capped_legacy_deficit_pct_gdp = ((total_capped_spend_usd - rev_legacy_total_usd) / gdp_usd) * 100.0

        # Proactive fiscal reform (shifts revenue onto capital, land & monopoly rents smoothly 2028–2035)
        reform_weight = 0.0 if yr <= 2027 else min(1.0, (yr - 2027) / 8.0)
        eff_cap_tax = spec.legacy_capital_tax_rate + reform_weight * (
            spec.reformed_capital_tax_rate - spec.legacy_capital_tax_rate
        )
        rev_reformed_usd = (
            spec.legacy_labor_tax_rate * labor_share_gdp * gdp_usd
            + eff_cap_tax * capital_land_mon_share_gdp * gdp_usd
        )
        reformed_balance_pct_gdp = ((rev_reformed_usd - total_legacy_spend_usd) / gdp_usd) * 100.0
        capped_reformed_balance_pct_gdp = ((rev_reformed_usd - total_capped_spend_usd) / gdp_usd) * 100.0

        annual_rows.append(
            {
                "year": yr,
                "economy": economy,
                "path": path.name,
                "cog_adoption_pct": float(step["cog_adoption_pct"]),
                "phys_robot_saturation_pct": float(step["phys_robot_saturation_pct"]),
                "global_robot_fleet_millions": float(step["global_robot_fleet_millions"]),
                "y_m_output_multiple": round(float(ts["y_m_material_output"]), 3),
                "gdp_per_capita_material_usd": round(gdp_usd, 1),
                "positional_price_index": round(float(ts["positional_price_index_vs_material"]), 3),
                "w_c_usd_hr": round(float(ts["w_c_real_usd_hr"]), 2),
                "w_p_usd_hr": round(float(ts["w_p_real_usd_hr"]), 2),
                "w_h_usd_hr": round(float(ts["w_h_approx_usd_hr"]), 2),
                "total_human_labor_share_pct": round(labor_share_gdp * 100.0, 2),
                "material_labor_share_pct": round(float(ts["material_labor_share_gdp"]) * 100.0, 2),
                "chess_labor_share_pct": round(float(ts["chess_labor_share_gdp"]) * 100.0, 2),
                "material_employed_pct": round(mat_emp_share * 100.0, 2),
                "chess_employed_capped_pct": round(emp_h_capped * 100.0, 2),
                "unemployment_total_pct": round(u_total * 100.0, 2),
                "post_work_non_employed_pct": round(u_capped_total * 100.0, 2),
                "unemployment_cog_hump_pct": round(u_cog_pool * 100.0, 2),
                "unemployment_phys_hump_pct": round(u_phys_pool * 100.0, 2),
                "public_core_spend_pct_gdp": round((public_core_spend_usd / gdp_usd) * 100.0, 2),
                "transfer_spend_pct_gdp": round((transfer_spend_usd / gdp_usd) * 100.0, 2),
                "legacy_tax_rev_pct_gdp": round(legacy_rev_pct_gdp, 2),
                "legacy_fiscal_deficit_pct_gdp": round(legacy_deficit_pct_gdp, 2),
                "reformed_fiscal_surplus_pct_gdp": round(reformed_balance_pct_gdp, 2),
                "capped_legacy_fiscal_deficit_pct_gdp": round(capped_legacy_deficit_pct_gdp, 2),
                "capped_reformed_fiscal_surplus_pct_gdp": round(capped_reformed_balance_pct_gdp, 2),
            }
        )

    peak_u_row = max(annual_rows, key=lambda r: float(r["unemployment_total_pct"]))
    peak_cog_row = max(annual_rows, key=lambda r: float(r["unemployment_cog_hump_pct"]))
    peak_phys_row = max(annual_rows, key=lambda r: float(r["unemployment_phys_hump_pct"]))
    peak_def_row = max(annual_rows, key=lambda r: float(r["legacy_fiscal_deficit_pct_gdp"]))
    peak_cap_def_row = max(annual_rows, key=lambda r: float(r["capped_legacy_fiscal_deficit_pct_gdp"]))
    min_rev_row = min(annual_rows, key=lambda r: float(r["legacy_tax_rev_pct_gdp"]))

    return {
        "economy": economy,
        "path": path.name,
        "chess_absorption_cap_pct": round(spec.chess_absorption_cap * 100.0, 1),
        "summary": {
            "peak_unemployment_pct": peak_u_row["unemployment_total_pct"],
            "peak_unemployment_year": peak_u_row["year"],
            "post_work_2056_pct": annual_rows[-1]["post_work_non_employed_pct"],
            "material_employed_2026_pct": annual_rows[0]["material_employed_pct"],
            "material_employed_2056_pct": annual_rows[-1]["material_employed_pct"],
            "peak_cog_hump_pct": peak_cog_row["unemployment_cog_hump_pct"],
            "peak_cog_hump_year": peak_cog_row["year"],
            "peak_phys_hump_pct": peak_phys_row["unemployment_phys_hump_pct"],
            "peak_phys_hump_year": peak_phys_row["year"] if float(peak_phys_row["unemployment_phys_hump_pct"]) >= 0.5 else None,
            "decoupling_gap_years": (
                int(peak_phys_row["year"]) - int(peak_cog_row["year"])
                if float(peak_phys_row["unemployment_phys_hump_pct"]) >= 0.5
                else None
            ),
            "peak_legacy_deficit_pct_gdp": peak_def_row["legacy_fiscal_deficit_pct_gdp"],
            "peak_legacy_deficit_year": peak_def_row["year"],
            "peak_capped_legacy_deficit_pct_gdp": peak_cap_def_row["capped_legacy_fiscal_deficit_pct_gdp"],
            "peak_capped_legacy_deficit_year": peak_cap_def_row["year"],
            "min_legacy_tax_rev_pct_gdp": min_rev_row["legacy_tax_rev_pct_gdp"],
            "tax_rev_2026_pct_gdp": annual_rows[0]["legacy_tax_rev_pct_gdp"],
            "reformed_balance_2045_pct_gdp": next(
                r["reformed_fiscal_surplus_pct_gdp"] for r in annual_rows if r["year"] == 2045
            ),
            "capped_reformed_balance_2045_pct_gdp": next(
                r["capped_reformed_fiscal_surplus_pct_gdp"] for r in annual_rows if r["year"] == 2045
            ),
        },
        "annual": annual_rows,
    }
