"""Three-sector general equilibrium: Material Deflation vs. Positional Inflation & the Chess Economy.

Models non-homothetic Stone-Geary preferences over:
  1. Reproducible Material goods (M): numeraire (P_M = 1), subsistence floor m_bar.
  2. Irreducible Positional goods (P): fixed supply Q_P = 1 (prime urban land, status, unique art).
  3. Human-Authenticity / 'Chess Economy' services (H): produced exclusively by human labor
     (live sports, authentic art, companionship, politics, governance, luxury human care).

Fixes from v1.0 review (H1, H2, H3):
- Anchors total human workforce endowment to fixed 2026 baseline preferences (`baseline_bif`)
  so sweeping future authenticity demand (beta_H) NEVER inflates total population/labor!
- Tracks explicit cognitive and physical worker headcounts/hours (`H_c,0 = L_c,0 / w_c,0`,
  `H_p,0 = L_p,0 / w_p,0`) and lets cognitive and physical workers migrate INDEPENDENTLY
  into the Chess Economy H based on actual USD/hr wages (`w_c_usd_hr`, `w_p_usd_hr` vs `w_H_usd_hr`).
- Eliminates the artificial 65% arbitrage distortion (allows up to 92% reallocation into H)
  and explicitly reports `chess_cap_binding` and `w_h_to_w_m_ratio`.
- Calibrates `subsistence_m_bar` directly in M-units from Module 1's annual baskets.

See docs/decisions-and-assumptions.md entry A-018.
"""

from __future__ import annotations

from dataclasses import dataclass

from .production import EconomyProductionSpec, FactorPriceShock, solve_nested_ces_equilibrium


@dataclass(frozen=True)
class BifurcationSpec:
    """Preference weights over discretionary spending above material subsistence m_bar (in M-units)."""

    name: str
    subsistence_m_bar: float  # Material subsistence floor in M-units (calibrated to Module 1 baskets)
    beta_m: float  # Marginal budget share spent on extra material goods M
    beta_p: float  # Marginal budget share spent on fixed positional goods P (prime land, status)
    beta_h: float  # Marginal budget share spent on human-authenticity / chess-economy services H
    max_chess_labor_fraction: float = 0.92  # Up to 92% of workforce can shift to H as M automates


def calibrate_subsistence_m_bar(subsistence_share_of_total_gdp: float, beta_m: float) -> float:
    """Exact closed-form conversion from subsistence/GDP_2026 to M-units.

    Since total 2026 3-sector GDP in M-units is GDP_M0 = (1 - (1 - beta_m) * m_bar) / beta_m,
    setting m_bar = s * GDP_M0 yields m_bar = s / (beta_m + s * (1 - beta_m)).
    """
    if not (0.0 <= subsistence_share_of_total_gdp < 1.0):
        raise ValueError("subsistence_share_of_total_gdp must be in [0, 1)")
    return subsistence_share_of_total_gdp / (
        beta_m + subsistence_share_of_total_gdp * (1.0 - beta_m)
    )


def solve_three_sector_equilibrium(
    econ: EconomyProductionSpec,
    shock: FactorPriceShock,
    bif: BifurcationSpec,
    baseline_bif: BifurcationSpec | None = None,
) -> dict[str, float | str | bool]:
    """Solve exact 3-sector equilibrium with independent cognitive & physical wage arbitrage.

    Total human workforce hours are anchored strictly to `baseline_bif` (defaults to `bif`),
    ensuring total human population/hours remain invariant during beta_H preference sweeps.
    Cognitive and physical workers independently migrate into H whenever w_H exceeds their
    Material-sector USD/hr wage (and back into M if M pays more), equalizing wages cleanly.
    """
    b_sum = bif.beta_m + bif.beta_p + bif.beta_h
    if abs(b_sum - 1.0) > 1e-6:
        raise ValueError(f"Preference shares beta_m+beta_p+beta_h must sum to 1.0, got {b_sum}")
    if bif.beta_m <= 0:
        raise ValueError("beta_m must be strictly positive")

    ref_bif = baseline_bif if baseline_bif is not None else bif

    # Step 1: Fixed 2026 baseline workforce headcounts/hours (in M-unit / USD-per-hr consistent units)
    # In 2026 baseline (Y_M = 1.0, w_c = w_c0, w_p = w_p0):
    #   M cognitive income = alpha_c * omega_c  -> baseline hours H_c0 = (alpha_c * omega_c) / w_c0
    #   M physical income  = alpha_f * omega_p  -> baseline hours H_p0 = (alpha_f * omega_p) / w_p0
    l_c_base_inc = econ.alpha_c * econ.omega_c
    l_p_base_inc = econ.alpha_f * econ.omega_p
    h_c_0 = l_c_base_inc / econ.baseline_cog_wage_usd_hr
    h_p_0 = l_p_base_inc / econ.baseline_phys_wage_usd_hr
    h_m_0 = h_c_0 + h_p_0

    # Baseline 2026 hour-weighted average USD/hr wage in M (anchors w_H,0 at 2026!)
    w_h_base_usd_hr = (l_c_base_inc + l_p_base_inc) / h_m_0

    # Fixed 2026 baseline H and P spending anchored to `ref_bif` (invariant under beta_H sweeps!)
    ref_disc_0 = max(0.05, 1.0 - ref_bif.subsistence_m_bar)
    ref_spend_h_0 = (ref_bif.beta_h / ref_bif.beta_m) * ref_disc_0
    ref_spend_p_0 = (ref_bif.beta_p / ref_bif.beta_m) * ref_disc_0
    h_h_0 = ref_spend_h_0 / w_h_base_usd_hr  # Fixed baseline hours already working in H in 2026

    # Total fixed human workforce hours (strictly invariant across all shocks & preference sweeps!)
    total_hours = h_c_0 + h_p_0 + h_h_0

    base_m = solve_nested_ces_equilibrium(econ, shock)

    # Step 2: Independent allocation of cognitive hours (h_c) and physical hours (h_p) remaining in M;
    # remainder h_h = total_hours - h_c - h_p works in Chess Economy H at wage w_H = spend_h / h_h.
    # Bound h_c in [min_frac*h_c_0, max_c], h_p in [min_frac*h_p_0, max_p], and h_h <= max_chess * total_hours.
    min_h_c = 0.03 * h_c_0
    min_h_p = 0.03 * h_p_0
    max_h_h = bif.max_chess_labor_fraction * total_hours
    min_h_h = 0.02 * total_hours

    h_c = h_c_0
    h_p = h_p_0
    step = 0.35

    for _ in range(180):
        h_h = total_hours - h_c - h_p
        s_iter = FactorPriceShock(
            name=shock.name,
            p_c_phys=shock.p_c_phys,
            p_p_phys=shock.p_p_phys,
            p_e=shock.p_e,
            mu_c=shock.mu_c,
            mu_p=shock.mu_p,
            l_c_supply=shock.l_c_supply * (h_c / h_c_0),
            l_p_supply=shock.l_p_supply * (h_p / h_p_0),
            t_supply=shock.t_supply,
        )
        m_res = solve_nested_ces_equilibrium(econ, s_iter)
        y_m = float(m_res["real_output_y_m"])
        discretionary = max(0.05 * y_m, y_m - bif.subsistence_m_bar)
        spend_h = (bif.beta_h / bif.beta_m) * discretionary

        # Actual USD/hr wages and 2026-normalized skill-relative indices:
        # At 2026 baseline, w_c_idx = w_p_idx = w_h_idx = 1.0 identically (heterogeneous skill
        # equilibrium: zero spurious migration at 2026!). Under automation shocks, each skill
        # pool migrates independently into H whenever w_h_idx > w_skill_idx (e.g., displaced
        # cognitive workers shift to H first while booming physical trades stay in M!).
        w_c_idx = float(m_res["w_c_real_index"])
        w_p_idx = float(m_res["w_p_real_index"])
        w_h_usd = spend_h / h_h
        w_h_idx = w_h_usd / w_h_base_usd_hr

        new_h_c = h_c * ((w_c_idx / max(1e-6, w_h_idx)) ** (step * 0.5))
        new_h_p = h_p * ((w_p_idx / max(1e-6, w_h_idx)) ** (step * 0.5))

        # Enforce skill-pool ceilings (cognitive workers can move between M_c and H; physical between M_p and H;
        # we allow up to baseline + half of baseline H pool in each M nest so 2026 baseline sits cleanly interior)
        new_h_c = max(min_h_c, min(h_c_0 + 0.5 * h_h_0, new_h_c))
        new_h_p = max(min_h_p, min(h_p_0 + 0.5 * h_h_0, new_h_p))

        # Enforce total Chess Economy hours bounds [min_h_h, max_h_h]
        new_h_h = total_hours - new_h_c - new_h_p
        if new_h_h > max_h_h:
            # Keep total_hours - max_h_h in M, split proportionally to current new_h_c / new_h_p
            m_target = total_hours - max_h_h
            scale_m = m_target / max(1e-9, new_h_c + new_h_p)
            new_h_c *= scale_m
            new_h_p *= scale_m
        elif new_h_h < min_h_h:
            m_target = total_hours - min_h_h
            scale_m = m_target / max(1e-9, new_h_c + new_h_p)
            new_h_c *= scale_m
            new_h_p *= scale_m

        if abs(new_h_c - h_c) / total_hours < 1e-8 and abs(new_h_p - h_p) / total_hours < 1e-8:
            h_c, h_p = new_h_c, new_h_p
            break
        h_c, h_p = new_h_c, new_h_p

    # Final exact evaluation
    h_h = total_hours - h_c - h_p
    s_final = FactorPriceShock(
        name=shock.name,
        p_c_phys=shock.p_c_phys,
        p_p_phys=shock.p_p_phys,
        p_e=shock.p_e,
        mu_c=shock.mu_c,
        mu_p=shock.mu_p,
        l_c_supply=shock.l_c_supply * (h_c / h_c_0),
        l_p_supply=shock.l_p_supply * (h_p / h_p_0),
        t_supply=shock.t_supply,
    )
    m_res = solve_nested_ces_equilibrium(econ, s_final)
    y_m = float(m_res["real_output_y_m"])
    discretionary = max(0.05 * y_m, y_m - bif.subsistence_m_bar)

    spend_h = (bif.beta_h / bif.beta_m) * discretionary
    spend_p = (bif.beta_p / bif.beta_m) * discretionary
    total_gdp_real_m_units = y_m + spend_h + spend_p

    # Exact Walras's Law check: M demand = m_bar + beta_m * (total_gdp - m_bar) == y_m
    m_demand_check = bif.subsistence_m_bar + bif.beta_m * (total_gdp_real_m_units - bif.subsistence_m_bar)
    walras_residual = abs(m_demand_check - y_m) / max(1.0, y_m)

    # Positional price P_P normalized to fixed 2026 baseline (= 1.00 identically at 2026!)
    p_p_index_vs_material = spend_p / ref_spend_p_0

    # Exact USD/hr wages (dimensionally consistent: M-unit income / hours = USD/hr!)
    w_c_usd = float(m_res["w_c_real_usd_hr"])
    w_p_usd = float(m_res["w_p_real_usd_hr"])
    w_h_usd = spend_h / h_h
    w_h_real_index = w_h_usd / w_h_base_usd_hr

    # Hour-weighted average USD/hr wage and skill-relative wage index remaining in M
    avg_m_wage_usd = (w_c_usd * h_c + w_p_usd * h_p) / max(1e-9, h_c + h_p)
    avg_m_wage_idx = (
        float(m_res["w_c_real_index"]) * h_c + float(m_res["w_p_real_index"]) * h_p
    ) / max(1e-9, h_c + h_p)
    chess_cap_binding = bool(h_h >= max_h_h - 1e-6 * total_hours)

    # Exact income pools in M units
    labor_m_income = float(m_res["share_human_labor_total"]) * y_m
    total_human_labor_income = labor_m_income + spend_h
    total_human_labor_share_gdp = total_human_labor_income / total_gdp_real_m_units

    k_ai_income = float(m_res["share_ai_compute_capex"]) * y_m
    k_robot_income = float(m_res["share_robot_capex"]) * y_m
    monopoly_income = float(m_res["share_monopoly_rent"]) * y_m
    energy_income = float(m_res["share_energy_materials"]) * y_m
    land_m_income = float(m_res["share_land_resources"]) * y_m
    positional_rent_income = spend_p

    # Exact Stone-Geary discretionary price index (deflates ONLY discretionary spending above m_bar!)
    # P_disc = P_M^beta_m * P_P^beta_p * (w_H / w_H0)^beta_h  (equals 1.00 identically at 2026!)
    discretionary_price_index_vs_m = (
        (1.0**bif.beta_m) * (p_p_index_vs_material**bif.beta_p) * (max(1e-6, w_h_real_index) ** bif.beta_h)
    )

    return {
        "economy": econ.name,
        "shock": shock.name,
        "preference_regime": bif.name,
        "y_m_material_output": y_m,
        "y_m_no_migration_ref": float(base_m["real_output_y_m"]),
        "total_gdp_in_material_units": total_gdp_real_m_units,
        "chess_economy_gdp_share": spend_h / total_gdp_real_m_units,
        "positional_goods_gdp_share": spend_p / total_gdp_real_m_units,
        "material_sector_gdp_share": y_m / total_gdp_real_m_units,
        "chess_workforce_share": h_h / total_hours,
        "cog_m_workforce_share_of_2026": h_c / h_c_0,
        "phys_m_workforce_share_of_2026": h_p / h_p_0,
        "chess_cap_binding": chess_cap_binding,
        "w_h_to_w_m_ratio": w_h_real_index / max(1e-6, avg_m_wage_idx),
        "w_h_real_material_index": w_h_real_index,
        "w_h_approx_usd_hr": w_h_usd,
        "w_c_real_usd_hr": w_c_usd,
        "w_p_real_usd_hr": w_p_usd,
        "avg_m_wage_usd_hr": avg_m_wage_usd,
        "positional_price_index_vs_material": p_p_index_vs_material,
        "discretionary_price_index_vs_material": discretionary_price_index_vs_m,
        "total_human_labor_share_gdp": total_human_labor_share_gdp,
        "chess_labor_share_gdp": spend_h / total_gdp_real_m_units,
        "material_labor_share_gdp": labor_m_income / total_gdp_real_m_units,
        "monopoly_rent_share_gdp": monopoly_income / total_gdp_real_m_units,
        "capital_and_energy_share_gdp": (k_ai_income + k_robot_income + energy_income) / total_gdp_real_m_units,
        "land_and_positional_share_gdp": (land_m_income + positional_rent_income) / total_gdp_real_m_units,
        "pool_labor_m": labor_m_income,
        "pool_labor_h": spend_h,
        "pool_ai_robot_energy_cap": k_ai_income + k_robot_income + energy_income,
        "pool_monopoly_rent": monopoly_income,
        "pool_land_positional": land_m_income + positional_rent_income,
        "walras_residual": walras_residual,
    }
