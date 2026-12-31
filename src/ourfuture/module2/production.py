"""Nested Constant Elasticity of Substitution (CES) production & factor-share equilibrium.

Models reproducible material/service output Y_M with two inner automation nests:
- Cognitive nest C(L_c, K_c) with substitution elasticity sigma_c (true-ASI baseline 5.0)
- Physical nest F(L_p, K_p) with substitution elasticity sigma_p (true-ASI baseline 3.5)
combined in an outer complementary nest Y_M(C, F, E, T) with elasticity sigma_out < 1
(Baumol's cost disease: energy E and fixed land/resources T are complementary to C and F).

Calibrated to BOTH OECD (developed) and Developing (Global South) representative economies,
consuming Module 1's physical cost floors directly. Satisfies Euler's theorem identically.
See docs/decisions-and-assumptions.md entries A-016 through A-019.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from scipy.optimize import brentq


@dataclass(frozen=True)
class EconomyProductionSpec:
    """Calibrated baseline 2026 CES structure for a representative economy."""

    name: str  # e.g. "OECD" or "Developing"
    # Baseline 2026 outer factor shares (must sum to 1.0)
    alpha_c: float  # Cognitive tasks share (human cognitive + AI compute)
    alpha_f: float  # Physical tasks share (human physical + robotics)
    alpha_e: float  # Energy & raw materials share
    alpha_t: float  # Fixed physical land & non-reproducible natural resources share
    # Baseline 2026 human share inside each task nest (1 - share = baseline machine share)
    omega_c: float  # Baseline human share of cognitive nest (e.g., 0.92 OECD, 0.97 Developing)
    omega_p: float  # Baseline human share of physical nest (e.g., 0.92 OECD, 0.98 Developing)
    # Elasticities of substitution (true ASI baseline: near-perfect substitutes, A-016)
    sigma_c: float = 5.0  # Cognitive human <-> ASI compute (near-perfect substitute)
    sigma_p: float = 3.5  # Physical human <-> Dexterous robotics (near-perfect substitute)
    sigma_out: float = 0.6  # Outer nest C, F, E, T (< 1: complementary / Baumol)
    # Baseline 2026 reference wages (USD/hr) & GDP per capita (USD/yr, 2026 USD)
    baseline_cog_wage_usd_hr: float = 55.0
    baseline_phys_wage_usd_hr: float = 28.0
    baseline_gdp_per_capita_usd: float = 60_000.0


@dataclass(frozen=True)
class FactorPriceShock:
    """Exogenous real physical cost floors & market markups relative to 2026 baseline (= 1.0)."""

    name: str
    # Physical marginal cost index relative to 2026 baseline (<= 1.0 as tech improves)
    p_c_phys: float  # AI cognitive effective physical cost index (baseline = 1.0)
    p_p_phys: float  # Robotic physical effective cost index (baseline = 1.0)
    p_e: float  # Real energy & materials price index (baseline = 1.0)
    # Upstream market power markups (>= 1.0; 1.0 = marginal-cost pricing)
    mu_c: float = 1.0  # AI / frontier intelligence markup
    mu_p: float = 1.0  # Robotics hardware / ecosystem markup
    # Relative labor & land supply indices (1.0 = calibrated 2026 Material-sector baseline)
    l_c_supply: float = 1.0
    l_p_supply: float = 1.0
    t_supply: float = 1.0


def _ces_unit_cost(weights: tuple[float, ...], prices: tuple[float, ...], sigma: float) -> float:
    """Calibrated share-form CES unit cost function (equals 1.0 when all prices = 1.0)."""
    if abs(sigma - 1.0) < 1e-8:
        prod = 1.0
        for w, p in zip(weights, prices):
            prod *= p**w
        return prod
    exponent = 1.0 - sigma
    total = sum(w * (p**exponent) for w, p in zip(weights, prices))
    return total ** (1.0 / exponent)


def solve_nested_ces_equilibrium(
    econ: EconomyProductionSpec,
    shock: FactorPriceShock,
) -> dict[str, float | str]:
    """Solve exact zero-profit + factor-market-clearing nested CES equilibrium.

    Numeraire: Material output price P_M = 1.0 (all real quantities and wages are measured
    in units of the reproducible material good Y_M; at baseline all prices = 1.0, Y_M = 1.0).

    From Shephard's Lemma with calibrated baseline endowments:
      1) Zero-profit outer unit cost: P_M(w_c, w_p, r_T) = 1.0
      2) Cognitive labor clearing: L_c = Y_M * alpha_c * P_C^(sigma_c - sigma_out) * omega_c * w_c^(-sigma_c)
      3) Physical labor clearing:  L_p = Y_M * alpha_f * P_F^(sigma_p - sigma_out) * omega_p * w_p^(-sigma_p)
      4) Fixed land clearing:      T   = Y_M * alpha_t * r_T^(-sigma_out)

    Solved to 1e-13 precision via nested 1D bracketed root-finding (brentq).
    """
    share_sum = econ.alpha_c + econ.alpha_f + econ.alpha_e + econ.alpha_t
    if abs(share_sum - 1.0) > 1e-6:
        raise ValueError(f"Outer factor shares must sum to 1.0, got {share_sum}")
    if shock.p_c_phys <= 0 or shock.p_p_phys <= 0 or shock.p_e <= 0:
        raise ValueError("Physical price indices must be strictly positive")
    if shock.mu_c < 1.0 or shock.mu_p < 1.0:
        raise ValueError("Markups mu_c, mu_p must be >= 1.0")
    if shock.l_c_supply <= 0 or shock.l_p_supply <= 0 or shock.t_supply <= 0:
        raise ValueError("Endowment supplies must be strictly positive")
    for s_name, s_val in (("sigma_c", econ.sigma_c), ("sigma_p", econ.sigma_p), ("sigma_out", econ.sigma_out)):
        if math.isnan(s_val) or s_val <= 0.0:
            raise ValueError(f"{s_name} must be strictly positive (or +inf for inner nests), got {s_val}")
    if math.isinf(econ.sigma_out):
        raise ValueError("sigma_out must be finite")

    p_c_eff = shock.p_c_phys * shock.mu_c
    p_p_eff = shock.p_p_phys * shock.mu_p
    # Calibrated physical endowments so baseline (l_c_supply=l_p_supply=t_supply=1, prices=1)
    # clears identically at Y_M = 1.0, w_c = 1.0, w_p = 1.0, r_T = 1.0.
    l_c_endow = shock.l_c_supply * (econ.alpha_c * econ.omega_c)
    l_p_endow = shock.l_p_supply * (econ.alpha_f * econ.omega_p)
    t_endow = shock.t_supply * econ.alpha_t

    def solve_inner_wage(
        r_t: float,
        alpha_nest: float,
        omega_h: float,
        sigma_in: float,
        p_k_eff: float,
        l_endow: float,
    ) -> tuple[float, float]:
        """Given r_T (hence Y_M), solve uniquely for human wage w_h and nest price P_nest.

        Handles both finite CES (0 < sigma_in < inf) and the exact linear perfect-substitute
        ASI limit (sigma_in = math.inf, where C = L + K and machines cap wages at w <= p_k_eff).
        """
        y_m = (t_endow / econ.alpha_t) * (r_t**econ.sigma_out)

        if sigma_in == math.inf:
            # Linear perfect-substitute limit: unit cost P_nest = min(w, p_k_eff).
            # If total nest demand at p_k_eff exceeds human endowment, machines are hired
            # (K > 0) and pin the human wage ceiling at w_star = p_k_eff.
            demand_at_pk = y_m * alpha_nest * (p_k_eff ** (-econ.sigma_out))
            if demand_at_pk >= l_endow:
                return p_k_eff, p_k_eff
            # Otherwise humans alone satisfy nest demand below p_k_eff (K = 0)
            w_star = (y_m * alpha_nest / l_endow) ** (1.0 / econ.sigma_out)
            return w_star, w_star

        def residual(log_w: float) -> float:
            w = math.exp(log_w)
            p_nest = _ces_unit_cost((omega_h, 1.0 - omega_h), (w, p_k_eff), sigma_in)
            demand = (
                y_m
                * alpha_nest
                * omega_h
                * (p_nest ** (sigma_in - econ.sigma_out))
                * (w ** (-sigma_in))
            )
            return demand - l_endow

        lo, hi = -30.0, 20.0
        while residual(lo) < 0:
            lo -= 15.0
        while residual(hi) > 0:
            hi += 15.0
        log_w_star = brentq(residual, lo, hi, xtol=1e-13, rtol=1e-13)
        w_star = math.exp(log_w_star)
        p_nest_star = _ces_unit_cost((omega_h, 1.0 - omega_h), (w_star, p_k_eff), sigma_in)
        return w_star, p_nest_star

    def outer_unit_cost_residual(log_r_t: float) -> float:
        r_t = math.exp(log_r_t)
        _, p_c_nest = solve_inner_wage(
            r_t, econ.alpha_c, econ.omega_c, econ.sigma_c, p_c_eff, l_c_endow
        )
        _, p_f_nest = solve_inner_wage(
            r_t, econ.alpha_f, econ.omega_p, econ.sigma_p, p_p_eff, l_p_endow
        )
        p_m = _ces_unit_cost(
            (econ.alpha_c, econ.alpha_f, econ.alpha_e, econ.alpha_t),
            (p_c_nest, p_f_nest, shock.p_e, r_t),
            econ.sigma_out,
        )
        return p_m - 1.0

    # P_M(r_T) is strictly increasing in r_T -> unique bracketed root
    lo_r, hi_r = -15.0, 15.0
    while outer_unit_cost_residual(lo_r) > 0:
        lo_r -= 10.0
    while outer_unit_cost_residual(hi_r) < 0:
        hi_r += 10.0
    log_r_t_star = brentq(outer_unit_cost_residual, lo_r, hi_r, xtol=1e-13, rtol=1e-13)
    r_t = math.exp(log_r_t_star)

    w_c, p_c_nest = solve_inner_wage(
        r_t, econ.alpha_c, econ.omega_c, econ.sigma_c, p_c_eff, l_c_endow
    )
    w_p, p_f_nest = solve_inner_wage(
        r_t, econ.alpha_f, econ.omega_p, econ.sigma_p, p_p_eff, l_p_endow
    )
    y_m = (t_endow / econ.alpha_t) * (r_t**econ.sigma_out)

    # Exact Shephard's Lemma quantities for elastically supplied inputs
    c_qty = y_m * econ.alpha_c * (p_c_nest ** (-econ.sigma_out))
    f_qty = y_m * econ.alpha_f * (p_f_nest ** (-econ.sigma_out))
    e_qty = y_m * econ.alpha_e * (shock.p_e ** (-econ.sigma_out))

    k_c_qty = (
        max(0.0, c_qty - l_c_endow)
        if econ.sigma_c == math.inf
        else c_qty * (1.0 - econ.omega_c) * ((p_c_eff / p_c_nest) ** (-econ.sigma_c))
    )
    k_p_qty = (
        max(0.0, f_qty - l_p_endow)
        if econ.sigma_p == math.inf
        else f_qty * (1.0 - econ.omega_p) * ((p_p_eff / p_f_nest) ** (-econ.sigma_p))
    )

    # Exact income payments (in real material output units; must sum identically to y_m!)
    pay_l_c = w_c * l_c_endow
    pay_l_p = w_p * l_p_endow
    pay_k_c_cost = shock.p_c_phys * k_c_qty  # Physical compute hardware + energy capital return
    pay_k_c_rent = (shock.mu_c - 1.0) * shock.p_c_phys * k_c_qty  # AI monopoly/oligopoly rent
    pay_k_p_cost = shock.p_p_phys * k_p_qty  # Physical robotics hardware capital return
    pay_k_p_rent = (shock.mu_p - 1.0) * shock.p_p_phys * k_p_qty  # Robotics markup rent
    pay_e = shock.p_e * e_qty  # Energy & raw materials capital return
    pay_t = r_t * t_endow  # Fixed land & scarce-complement rent

    total_income_check = (
        pay_l_c + pay_l_p + pay_k_c_cost + pay_k_c_rent + pay_k_p_cost + pay_k_p_rent + pay_e + pay_t
    )
    euler_residual = abs(total_income_check - y_m) / max(1.0, y_m)

    # Income shares (sum = 1.0 identically)
    s_l_c = pay_l_c / y_m
    s_l_p = pay_l_p / y_m
    s_labor_total = s_l_c + s_l_p
    s_k_ai_phys = pay_k_c_cost / y_m
    s_k_robot_phys = pay_k_p_cost / y_m
    s_monopoly_rent = (pay_k_c_rent + pay_k_p_rent) / y_m
    s_energy = pay_e / y_m
    s_land = pay_t / y_m
    s_capital_and_rents = 1.0 - s_labor_total

    material_price_index_vs_gdp = 1.0 / y_m

    return {
        "economy": econ.name,
        "shock": shock.name,
        "real_output_y_m": y_m,
        "gdp_per_capita_real_usd": y_m * econ.baseline_gdp_per_capita_usd,
        "material_price_index_vs_gdp": material_price_index_vs_gdp,
        "w_c_real_index": w_c,
        "w_p_real_index": w_p,
        "w_c_real_usd_hr": w_c * econ.baseline_cog_wage_usd_hr,
        "w_p_real_usd_hr": w_p * econ.baseline_phys_wage_usd_hr,
        "r_t_real_index": r_t,
        "k_c_quantity": k_c_qty,
        "k_p_quantity": k_p_qty,
        "e_quantity": e_qty,
        "share_human_cognitive": s_l_c,
        "share_human_physical": s_l_p,
        "share_human_labor_total": s_labor_total,
        "share_ai_compute_capex": s_k_ai_phys,
        "share_robot_capex": s_k_robot_phys,
        "share_monopoly_rent": s_monopoly_rent,
        "share_energy_materials": s_energy,
        "share_land_resources": s_land,
        "share_capital_and_rents_total": s_capital_and_rents,
        "euler_residual": euler_residual,
    }


def default_economy_specs() -> dict[str, EconomyProductionSpec]:
    """Calibrated 2026 baseline production structures for OECD and Developing economies.

    - OECD: High-wage service/cognitive economy (65.3% total human labor share: 38.6% cognitive,
      26.7% physical; 11.0% energy/materials; 18.0% land/non-reproducible capital; 5.7% early automation).
    - Developing: Labor-abundant physical/agrarian/manufacturing economy (64.5% human labor share:
      17.5% cognitive, 47.0% physical; 15.0% energy/materials; 19.0% land/resources; 1.5% early automation).
    """
    return {
        "OECD": EconomyProductionSpec(
            name="OECD",
            alpha_c=0.42,
            alpha_f=0.29,
            alpha_e=0.11,
            alpha_t=0.18,
            omega_c=0.92,
            omega_p=0.92,
            sigma_c=5.0,
            sigma_p=3.5,
            sigma_out=0.60,
            baseline_cog_wage_usd_hr=55.0,
            baseline_phys_wage_usd_hr=28.0,
            baseline_gdp_per_capita_usd=60_000.0,
        ),
        "Developing": EconomyProductionSpec(
            name="Developing",
            alpha_c=0.18,
            alpha_f=0.48,
            alpha_e=0.15,
            alpha_t=0.19,
            omega_c=0.97,
            omega_p=0.98,
            sigma_c=5.0,
            sigma_p=3.5,
            sigma_out=0.60,
            baseline_cog_wage_usd_hr=10.0,
            baseline_phys_wage_usd_hr=4.0,
            baseline_gdp_per_capita_usd=8_500.0,
        ),
    }
