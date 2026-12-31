"""Income distribution, Gini inequality, and redistribution regimes (Laissez-Faire, UBI, UBE, Patronage).

Calibrates 5-tier household wealth & skill cohorts to World Inequality Database (WID)
benchmarks for both OECD and Developing economies, evaluating pre- and post-redistribution
Gini, Top 1% share, Bottom 50% subsistence coverage (linked to Module 1's real baskets!),
and Median Material vs. Composite Real Welfare.
See docs/decisions-and-assumptions.md entries A-019, A-020.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EconomyWealthProfile:
    """5-tier household distribution (Bottom 50%, Middle 40%, Next 9%, Top 0.9%, Top 0.1%)."""

    name: str
    pop_shares: tuple[float, ...]  # Must sum to 1.0
    labor_m_shares: tuple[float, ...]  # Share of Material-sector human wages
    labor_h_shares: tuple[float, ...]  # Share of Chess/Authenticity wages (superstar-skewed!)
    capital_shares: tuple[float, ...]  # Share of broad financial/productive capital (WID)
    land_pos_shares: tuple[float, ...]  # Share of real estate / positional land wealth
    monopoly_shares: tuple[float, ...]  # Share of frontier AI/robotics monopoly equity (ultra-concentrated!)
    baseline_gdp_per_capita_usd: float  # Baseline 2026 GDP/capita (constant 2026 USD)
    oecd_basket_usd_yr_2026: float  # Reference 2026 OECD-standard annual basket ($707*12)
    local_subsistence_usd_yr_2026: float  # Reference 2026 local subsistence annual basket


@dataclass(frozen=True)
class RedistributionSpec:
    """Institutional redistribution parameters."""

    name: str
    tax_rate_capital_and_land: float  # Flat tax on capital + land rents distributed per capita (UBI)
    tax_rate_monopoly: float  # Tax on monopoly/oligopoly AI rents distributed per capita
    citizen_equity_stake_ube: float  # Universal Basic Equity (UBE) citizen stake in AI/robot/land rents
    description: str


def compute_gini(pop_shares: tuple[float, ...], income_shares: list[float]) -> float:
    """Exact discrete Lorenz-curve Gini coefficient in [0, 1] for sorted income cohorts."""
    if len(pop_shares) != len(income_shares):
        raise ValueError("pop_shares and income_shares must have same length")
    total_inc = sum(income_shares)
    if total_inc <= 0:
        return 0.0
    norm_inc = [x / total_inc for x in income_shares]
    # Sort cohorts by per-capita income ascending so Lorenz curve is convex
    pairs = sorted(zip(pop_shares, norm_inc), key=lambda pair: pair[1] / pair[0])
    cum_y = 0.0
    area_under_lorenz = 0.0
    for p, y in pairs:
        area_under_lorenz += p * (cum_y + 0.5 * y)
        cum_y += y
    return max(0.0, min(1.0, 1.0 - 2.0 * area_under_lorenz))


def default_wealth_profiles() -> dict[str, EconomyWealthProfile]:
    """WID-inspired 5-tier wealth profiles for OECD and Developing economies.

    Tiers: (Bottom 50%, Middle 40%, Next 9%, Top 0.9%, Top 0.1%).
    Note: Chess-economy wages have a realistic Pareto/superstar tilt (top performers earn
    more, though broad service/care/coaching roles also employ Bottom 50% and Middle 40%).
    """
    tiers = (0.50, 0.40, 0.09, 0.009, 0.001)
    return {
        "OECD": EconomyWealthProfile(
            name="OECD",
            pop_shares=tiers,
            labor_m_shares=(0.24, 0.46, 0.23, 0.055, 0.015),
            labor_h_shares=(0.22, 0.42, 0.24, 0.08, 0.04),
            capital_shares=(0.02, 0.20, 0.42, 0.22, 0.14),
            land_pos_shares=(0.05, 0.35, 0.38, 0.15, 0.07),
            monopoly_shares=(0.005, 0.045, 0.20, 0.30, 0.45),
            baseline_gdp_per_capita_usd=60_000.0,
            oecd_basket_usd_yr_2026=706.8 * 12.0,
            local_subsistence_usd_yr_2026=706.8 * 12.0,
        ),
        "Developing": EconomyWealthProfile(
            name="Developing",
            pop_shares=tiers,
            labor_m_shares=(0.20, 0.44, 0.26, 0.075, 0.025),
            labor_h_shares=(0.20, 0.40, 0.26, 0.09, 0.05),
            capital_shares=(0.01, 0.14, 0.37, 0.26, 0.22),
            land_pos_shares=(0.04, 0.24, 0.38, 0.21, 0.13),
            monopoly_shares=(0.002, 0.018, 0.13, 0.30, 0.55),
            baseline_gdp_per_capita_usd=8_500.0,
            oecd_basket_usd_yr_2026=706.8 * 12.0,
            local_subsistence_usd_yr_2026=153.0 * 12.0,
        ),
    }


def default_redistribution_regimes() -> list[RedistributionSpec]:
    """Four institutional regimes comparing pre-redistribution vs. UBI, UBE, and Patronage."""
    return [
        RedistributionSpec(
            name="Laissez_Faire",
            tax_rate_capital_and_land=0.0,
            tax_rate_monopoly=0.0,
            citizen_equity_stake_ube=0.0,
            description="Zero redistribution: households rely strictly on market wages and existing capital/land ownership.",
        ),
        RedistributionSpec(
            name="Patronage_Minimal_Transfer",
            tax_rate_capital_and_land=0.05,
            tax_rate_monopoly=0.08,
            citizen_equity_stake_ube=0.0,
            description="Minimal safety net (5-8% rent tax); non-owners rely primarily on the Chess/Authenticity economy.",
        ),
        RedistributionSpec(
            name="Tax_Funded_UBI",
            tax_rate_capital_and_land=0.30,
            tax_rate_monopoly=0.45,
            citizen_equity_stake_ube=0.0,
            description="30% capital/land rent tax + 45% monopoly-rent tax distributed equally per capita as Universal Basic Income.",
        ),
        RedistributionSpec(
            name="Universal_Basic_Equity_UBE",
            tax_rate_capital_and_land=0.10,
            tax_rate_monopoly=0.20,
            citizen_equity_stake_ube=0.35,
            description="35% pre-committed citizen sovereign equity stake in productive capital & rents + 10-20% fiscal top-up.",
        ),
    ]


def compute_distribution_outcomes(
    three_sector_res: dict[str, float | str],
    profile: EconomyWealthProfile,
    redist: RedistributionSpec,
    baseline_total_gdp_m: float,
    capital_absorption_share: float = 0.0,
    land_absorption_share: float = 0.0,
) -> dict[str, float | str]:
    """Compute cohort real incomes, Gini, Top 1% share, and subsistence coverage ratios.

    All income pools from `bifurcation.py` are measured in real 2026 Material-good (M) units
    (P_M = 1.0), so expanding Y_M already incorporates material-cost deflation with zero
    double-counting. Scaling by `baseline_gdp_per_capita_usd / baseline_total_gdp_m` guarantees
    that 2026 baseline per-capita GDP sums identically to `profile.baseline_gdp_per_capita_usd`.

    When `capital_absorption_share` or `land_absorption_share` > 0 (vertical integration &
    balance-sheet buyout), those fractions of productive capital and land/positional pools
    transfer from broad WID wealth vectors (`capital_shares`, `land_pos_shares`) onto the
    concentrated frontier-owner balance sheet (`monopoly_shares`), preserving Euler adding-up
    identically.
    """
    if baseline_total_gdp_m <= 0:
        raise ValueError("baseline_total_gdp_m must be positive")
    if not (0.0 <= capital_absorption_share <= 1.0 and 0.0 <= land_absorption_share <= 1.0):
        raise ValueError("absorption shares must lie in [0, 1]")
    pool_lm = float(three_sector_res["pool_labor_m"])
    pool_lh = float(three_sector_res["pool_labor_h"])
    pool_cap_raw = float(three_sector_res["pool_ai_robot_energy_cap"])
    pool_mon_raw = float(three_sector_res["pool_monopoly_rent"])
    pool_land_raw = float(three_sector_res["pool_land_positional"])
    total_gdp_m = float(three_sector_res["total_gdp_in_material_units"])
    disc_price = float(three_sector_res["discretionary_price_index_vs_material"])

    # Effective combined redistribution share from non-labor factor pools (capped at 0.85).
    # Factor-level taxation applies cleanly to underlying factor pools (capital/land vs. explicit
    # monopoly markup rents) BEFORE routing the after-tax private residual of absorbed capital
    # and land onto frontier-owner balance sheets (`monopoly_shares`), preventing artificial
    # tax-bracket windfalls from asset transfers.
    eff_cap_land_share = min(
        0.85, redist.citizen_equity_stake_ube + (1.0 - redist.citizen_equity_stake_ube) * redist.tax_rate_capital_and_land
    )
    eff_mon_share = min(
        0.85, redist.citizen_equity_stake_ube + (1.0 - redist.citizen_equity_stake_ube) * redist.tax_rate_monopoly
    )

    public_dividend_pool = (
        eff_cap_land_share * (pool_cap_raw + pool_land_raw) + eff_mon_share * pool_mon_raw
    )
    after_tax_cap = (1.0 - eff_cap_land_share) * pool_cap_raw
    after_tax_land = (1.0 - eff_cap_land_share) * pool_land_raw
    after_tax_mon = (1.0 - eff_mon_share) * pool_mon_raw

    # Balance-sheet absorption: transfer captured after-tax capital & land residuals to frontier equity
    private_cap_pool = (1.0 - capital_absorption_share) * after_tax_cap
    private_land_pool = (1.0 - land_absorption_share) * after_tax_land
    private_mon_pool = (
        after_tax_mon
        + capital_absorption_share * after_tax_cap
        + land_absorption_share * after_tax_land
    )

    # Cohort total incomes in Material-good units
    cohort_incomes_m: list[float] = []
    for i, pop in enumerate(profile.pop_shares):
        inc = (
            pool_lm * profile.labor_m_shares[i]
            + pool_lh * profile.labor_h_shares[i]
            + private_cap_pool * profile.capital_shares[i]
            + private_land_pool * profile.land_pos_shares[i]
            + private_mon_pool * profile.monopoly_shares[i]
            + public_dividend_pool * pop
        )
        cohort_incomes_m.append(inc)

    # Exact calibration: at 2026 baseline, sum(cohort_incomes_m) == baseline_total_gdp_m
    # maps identically to profile.baseline_gdp_per_capita_usd (constant 2026 material USD).
    usd_per_m_unit = profile.baseline_gdp_per_capita_usd / baseline_total_gdp_m

    per_capita_usd_material = [
        (inc / pop) * usd_per_m_unit for inc, pop in zip(cohort_incomes_m, profile.pop_shares)
    ]

    # Exact Stone-Geary Composite Real Welfare: subsistence basket stays at P_M = 1.0,
    # while ONLY discretionary spending above local subsistence is deflated by `disc_price`!
    m_bar_usd = profile.local_subsistence_usd_yr_2026
    per_capita_usd_composite = [
        (m_bar_usd + (val - m_bar_usd) / disc_price) if val > m_bar_usd else val
        for val in per_capita_usd_material
    ]

    gini = compute_gini(profile.pop_shares, cohort_incomes_m)
    bottom_50_share = cohort_incomes_m[0] / total_gdp_m
    top_1_share = (cohort_incomes_m[3] + cohort_incomes_m[4]) / total_gdp_m

    bottom50_material_usd_yr = per_capita_usd_material[0]
    middle40_material_usd_yr = per_capita_usd_material[1]
    bottom50_composite_usd_yr = per_capita_usd_composite[0]
    middle40_composite_usd_yr = per_capita_usd_composite[1]

    public_dividend_usd_yr = public_dividend_pool * usd_per_m_unit
    total_gdp_per_capita_material_usd = total_gdp_m * usd_per_m_unit

    return {
        "economy": profile.name,
        "shock": str(three_sector_res["shock"]),
        "redistribution": redist.name,
        "total_gdp_per_capita_material_usd": total_gdp_per_capita_material_usd,
        "gini": gini,
        "bottom_50_income_share": bottom_50_share,
        "top_1_income_share": top_1_share,
        "public_dividend_per_capita_usd_yr": public_dividend_usd_yr,
        "bottom_50_real_material_usd_yr": bottom50_material_usd_yr,
        "middle_40_real_material_usd_yr": middle40_material_usd_yr,
        "bottom_50_real_composite_usd_yr": bottom50_composite_usd_yr,
        "middle_40_real_composite_usd_yr": middle40_composite_usd_yr,
        # Because incomes are in constant 2026 material-good USD, compare against 2026 basket cost
        # (no double-counting of material deflation!).
        "bottom_50_oecd_baskets_covered": bottom50_material_usd_yr / profile.oecd_basket_usd_yr_2026,
        "middle_40_oecd_baskets_covered": middle40_material_usd_yr / profile.oecd_basket_usd_yr_2026,
        "bottom_50_local_subsistence_covered": bottom50_material_usd_yr / profile.local_subsistence_usd_yr_2026,
    }
