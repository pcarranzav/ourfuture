"""Age-structured Leslie cohort global demographic projection (2026–2101).

Models 21 five-year age cohorts (0–4, 5–9, ..., 95–99, 100+) across three global regions
initialized to 2026 UN World Population Prospects (WPP 2024) baselines:
  - OECD (Developed): 1.38B, TFR 1.48
  - Developing (ex-Sub-Saharan Africa): 5.52B, TFR 1.95
  - Sub-Saharan Africa (SSA): 1.30B, TFR 4.10
  - World Total (2026): 8.20B

Evaluates four post-singularity demographic regimes:
  1. Baseline_AntiNatalist       (AI synthetic substitution + urban squeeze -> TFR 1.10–1.95, no LEV)
  2. Abundance_Pronatalist       (Cheap robotic childcare + spacious housing + UBE -> TFR 2.25–2.50)
  3. Radical_Longevity_LEV       (ASI medicine slashes age-specific mortality 88% around 2048 at low TFR)
  4. Cultural_Selection_TwoGroup (85% low-TFR regional targets vs. 15% high-TFR=3.70 subpopulation w/ 84% retention)

Exact cohort conservation: pop(t+5) == sum(survived_cohorts) + births_survived.
See docs/decisions-and-assumptions.md entry A-025.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

N_COHORTS = 21  # 0-4, 5-9, ..., 95-99, 100+
STEP_YEARS = 5
DEMO_YEARS = tuple(range(2026, 2102, STEP_YEARS))  # 16 steps: 2026, 2031, ..., 2101

# Normalized age-specific fertility weights across 5-year cohorts (sum = 1.0 over ages 15-44: idx 3..8)
ASFR_WEIGHTS = (
    0.0, 0.0, 0.0,
    0.07,  # 15-19
    0.22,  # 20-24
    0.30,  # 25-29
    0.25,  # 30-34
    0.13,  # 35-39
    0.03,  # 40-44
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
)
FEMALE_SHARE = 0.495  # Female share of reproductive cohorts


@dataclass(frozen=True)
class RegionDemoInit:
    """2026 UN WPP-calibrated initial population structure for a macro-region."""

    name: str
    pop_2026_billions: float
    tfr_2026: float
    base_life_exp_years: float  # 2026 life expectancy at birth (calibrates Gompertz mortality)
    age_shape_skew: float  # Controls initial young vs. aged cohort pyramid shape


@dataclass(frozen=True)
class DemographicRegimeSpec:
    """Parameters for a 2026–2101 post-singularity demographic trajectory."""

    name: str
    tfr_target_oecd: float
    tfr_target_dev_ex_ssa: float
    tfr_target_ssa: float
    mortality_reduction_max: float  # Fractional drop in age-specific mortality hazards (0.25 = normal, 0.88 = LEV)
    mortality_midpoint_year: float
    cultural_two_group: bool = False
    high_tfr_init_share: float = 0.15
    high_tfr_level: float = 3.70
    low_tfr_level: float = 1.00
    high_tfr_retention: float = 0.84  # Fraction of children born to high-TFR group who retain high-TFR norms
    description: str = ""


def default_region_inits() -> list[RegionDemoInit]:
    """2026 global population split summing to 8.20 billion (UN WPP 2024 cohort momentum)."""
    return [
        RegionDemoInit("OECD", 1.38, 1.48, 82.0, age_shape_skew=-0.002),
        RegionDemoInit("Developing_ex_SSA", 5.52, 1.95, 74.5, age_shape_skew=-0.011),
        RegionDemoInit("Sub_Saharan_Africa", 1.30, 4.10, 63.0, age_shape_skew=-0.030),
    ]


def default_demographic_regimes() -> list[DemographicRegimeSpec]:
    """Four distinct 21st-century post-singularity demographic attractors."""
    return [
        DemographicRegimeSpec(
            name="Baseline_AntiNatalist",
            tfr_target_oecd=1.10,
            tfr_target_dev_ex_ssa=1.35,
            tfr_target_ssa=1.95,
            mortality_reduction_max=0.25,  # Normal gradual medical progress (LE -> ~88-90)
            mortality_midpoint_year=2055.0,
            description="Synthetic companions + urban positional housing squeeze push fertility well below replacement without Radical Life Extension.",
        ),
        DemographicRegimeSpec(
            name="Abundance_Pronatalist",
            tfr_target_oecd=2.25,
            tfr_target_dev_ex_ssa=2.30,
            tfr_target_ssa=2.50,
            mortality_reduction_max=0.35,
            mortality_midpoint_year=2050.0,
            description="Robotic childcare, abundant spacious rural/suburban housing, and UBE relax family time/budget constraints and lift TFR slightly above replacement.",
        ),
        DemographicRegimeSpec(
            name="Radical_Longevity_LEV",
            tfr_target_oecd=1.20,
            tfr_target_dev_ex_ssa=1.40,
            tfr_target_ssa=1.95,
            mortality_reduction_max=0.88,  # ASI biology achieves near-Longevity Escape Velocity (LEV) around 2048!
            mortality_midpoint_year=2048.0,
            description="ASI-driven biological rejuvenation cuts age-specific mortality by 88% (near-LEV) despite low fertility, stabilizing population while global median age approaches 60 and OECD 65+ exceeds 60%.",
        ),
        DemographicRegimeSpec(
            name="Cultural_Selection_TwoGroup",
            tfr_target_oecd=1.00,
            tfr_target_dev_ex_ssa=1.10,
            tfr_target_ssa=1.60,
            mortality_reduction_max=0.25,
            mortality_midpoint_year=2055.0,
            cultural_two_group=True,
            high_tfr_init_share=0.15,
            high_tfr_level=3.70,
            low_tfr_level=1.00,
            high_tfr_retention=0.84,
            description="Two-subpopulation evolutionary demography: 85% drops to regional low-TFR targets (1.0–1.6) while a 15% high-fertility cultural subgroup (TFR 3.7, 84% retention) expands and reverses global decline late-century.",
        ),
    ]


def _implied_life_expectancy(probs: list[float]) -> float:
    """Compute period life expectancy at birth e_0 (years) from 5-year survival probabilities."""
    lx = 1.0
    person_years = 0.0
    for idx, s5 in enumerate(probs):
        if idx < N_COHORTS - 1:
            # Trapezoidal person-years lived in 5-year age interval [5i, 5i+5)
            person_years += STEP_YEARS * lx * (0.5 + 0.5 * s5)
            lx *= s5
        else:
            # Open-ended 100+ interval: geometric sum of surviving 5-year steps
            person_years += STEP_YEARS * lx / max(0.05, 1.0 - s5)
    return person_years


def _five_year_survival_probs(base_le: float, mort_reduction: float) -> list[float]:
    """Compute exact life-table 5-year cohort survival probabilities calibrated to `base_le`.

    Calibrates the Gompertz baseline scale via bisection so period life expectancy e_0 at
    `mort_reduction = 0` matches `base_le` (UN WPP 2024: 82.0 OECD, 74.5 Dev ex-SSA, 63.0 SSA)
    to within 0.05 years, then scales age-specific hazards by `(1 - mort_reduction)`.
    """
    def probs_for_scale(scale: float, haz_mult: float) -> list[float]:
        out: list[float] = []
        for idx in range(N_COHORTS):
            age_mid = idx * 5.0 + 2.5
            h_infant = 0.0028 * scale if idx == 0 else 0.0
            h_aging = (0.000032 * scale) * math.exp(0.092 * age_mid)
            annual_h = (h_infant + h_aging) * haz_mult
            s5 = math.exp(-STEP_YEARS * annual_h)
            out.append(max(0.02, min(0.9997, s5)))
        return out

    # Bisect Gompertz baseline scale so baseline period e_0 == base_le identically
    lo, hi = 0.05, 40.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        le_mid = _implied_life_expectancy(probs_for_scale(mid, 1.0))
        if le_mid > base_le:
            lo = mid
        else:
            hi = mid
    scale_star = 0.5 * (lo + hi)
    haz_mult = max(0.06, 1.0 - mort_reduction)
    return probs_for_scale(scale_star, haz_mult)


def _initial_cohort_vector(region: RegionDemoInit) -> list[float]:
    """Construct realistic 2026 initial 21-cohort population distribution (in billions)."""
    surv = _five_year_survival_probs(region.base_life_exp_years, mort_reduction=0.0)
    raw: list[float] = []
    cum_surv = 1.0
    for idx in range(N_COHORTS):
        age_mid = idx * 5.0 + 2.5
        # Combine survival curve with historical growth/aging tilt
        weight = cum_surv * math.exp(region.age_shape_skew * (age_mid - 35.0))
        raw.append(max(1e-6, weight))
        cum_surv *= surv[idx]
    tot = sum(raw)
    return [region.pop_2026_billions * (w / tot) for w in raw]


def _cohort_median_age(cohorts: list[float]) -> float:
    """Compute exact interpolated median age (years) from 5-year cohort populations."""
    tot = sum(cohorts)
    if tot <= 0:
        return 0.0
    half = 0.5 * tot
    cum = 0.0
    for idx, val in enumerate(cohorts):
        if cum + val >= half:
            frac = (half - cum) / max(1e-12, val)
            return idx * 5.0 + frac * 5.0
        cum += val
    return 100.0


def _step_leslie(
    cohorts: list[float],
    tfr: float,
    surv: list[float],
) -> tuple[list[float], float]:
    """Advance a 21-cohort population vector by 5 years with exact conservation.

    Applies infant mortality exactly 1.0x across birth->age 5 (consistent with `_implied_life_expectancy`):
    birth->(0-4) uses `sqrt(surv[0])` and (0-4)->(5-9) uses `sqrt(surv[0])` so cumulative survival
    from birth to age 5 equals `surv[0]` identically.
    """
    births = sum(cohorts[i] * FEMALE_SHARE * tfr * ASFR_WEIGHTS[i] for i in range(N_COHORTS))
    new_cohorts = [0.0] * N_COHORTS
    s_birth_0 = math.sqrt(surv[0])
    new_cohorts[0] = births * s_birth_0
    new_cohorts[1] = cohorts[0] * s_birth_0
    for i in range(2, N_COHORTS - 1):
        new_cohorts[i] = cohorts[i - 1] * surv[i - 1]
    new_cohorts[N_COHORTS - 1] = cohorts[N_COHORTS - 2] * surv[N_COHORTS - 2] + cohorts[N_COHORTS - 1] * surv[N_COHORTS - 1]
    return new_cohorts, births


def simulate_demographic_regime(
    regime: DemographicRegimeSpec,
    regions: list[RegionDemoInit] | None = None,
) -> dict[str, object]:
    """Run exact 2026–2101 Leslie cohort projection for all regions and world totals."""
    reg_list = regions if regions is not None else default_region_inits()

    # Maintain per-region cohort vectors (split into low-TFR & high-TFR groups if cultural_two_group=True)
    state: dict[str, dict[str, list[float]]] = {}
    for reg in reg_list:
        init_vec = _initial_cohort_vector(reg)
        if regime.cultural_two_group:
            hi = [v * regime.high_tfr_init_share for v in init_vec]
            lo = [v * (1.0 - regime.high_tfr_init_share) for v in init_vec]
            state[reg.name] = {"low": lo, "high": hi}
        else:
            state[reg.name] = {"all": init_vec}

    target_tfr_map = {
        "OECD": regime.tfr_target_oecd,
        "Developing_ex_SSA": regime.tfr_target_dev_ex_ssa,
        "Sub_Saharan_Africa": regime.tfr_target_ssa,
    }

    timeline: list[dict[str, float | int | str]] = []

    for yr in DEMO_YEARS:
        elapsed = yr - 2026
        # Smooth TFR transition over ~20 years (2026 -> 2046)
        tfr_blend = min(1.0, elapsed / 20.0)
        # Smooth mortality reduction S-curve
        z = max(-30.0, min(30.0, 0.20 * (yr - regime.mortality_midpoint_year)))
        z0 = max(-30.0, min(30.0, 0.20 * (2026.0 - regime.mortality_midpoint_year)))
        m0 = 1.0 / (1.0 + math.exp(-z0))
        mt = 1.0 / (1.0 + math.exp(-z))
        mort_red = regime.mortality_reduction_max * max(0.0, (mt - m0) / max(1e-9, 1.0 - m0))

        # Aggregate current-year statistics BEFORE stepping to yr + 5
        world_cohorts = [0.0] * N_COHORTS
        reg_pops: dict[str, float] = {}
        world_hi_pop = 0.0
        world_weighted_tfr_num = 0.0
        world_repro_pop = 0.0

        def _two_group_tfrs(reg: RegionDemoInit) -> tuple[float, float]:
            # Exact 2026 baseline preservation: at tfr_blend == 0, both groups start at a split
            # whose 0.85/0.15 weighted average equals `reg.tfr_2026` identically (zero year-0 TFR jump).
            tfr_hi_0 = min(regime.high_tfr_level, reg.tfr_2026 * 1.45) if reg.tfr_2026 < regime.high_tfr_level else reg.tfr_2026
            tfr_lo_0 = max(
                0.6,
                (reg.tfr_2026 - regime.high_tfr_init_share * tfr_hi_0) / max(1e-9, 1.0 - regime.high_tfr_init_share),
            )
            tfr_lo_target = target_tfr_map[reg.name]
            tfr_hi_target = max(regime.high_tfr_level, tfr_lo_target)
            return (
                tfr_lo_0 * (1.0 - tfr_blend) + tfr_lo_target * tfr_blend,
                tfr_hi_0 * (1.0 - tfr_blend) + tfr_hi_target * tfr_blend,
            )

        for reg in reg_list:
            if regime.cultural_two_group:
                lo_v = state[reg.name]["low"]
                hi_v = state[reg.name]["high"]
                comb = [a + b for a, b in zip(lo_v, hi_v)]
                world_hi_pop += sum(hi_v)
                tfr_lo, tfr_hi = _two_group_tfrs(reg)
                repro_lo = sum(lo_v[3:9])
                repro_hi = sum(hi_v[3:9])
                world_weighted_tfr_num += repro_lo * tfr_lo + repro_hi * tfr_hi
                world_repro_pop += repro_lo + repro_hi
            else:
                comb = state[reg.name]["all"]
                tfr_cur = reg.tfr_2026 * (1.0 - tfr_blend) + target_tfr_map[reg.name] * tfr_blend
                repro = sum(comb[3:9])
                world_weighted_tfr_num += repro * tfr_cur
                world_repro_pop += repro

            reg_pops[reg.name] = sum(comb)
            for i in range(N_COHORTS):
                world_cohorts[i] += comb[i]

        world_pop = sum(world_cohorts)
        pop_65_plus = sum(world_cohorts[13:])  # Ages 65+ (cohorts 13..20)
        pop_working_20_64 = sum(world_cohorts[4:13])  # Ages 20-64
        pop_under_20 = sum(world_cohorts[:4])
        oecd_cohorts = (
            [a + b for a, b in zip(state["OECD"]["low"], state["OECD"]["high"])]
            if regime.cultural_two_group
            else state["OECD"]["all"]
        )
        oecd_pop_65_pct = (sum(oecd_cohorts[13:]) / max(1e-9, sum(oecd_cohorts))) * 100.0

        timeline.append(
            {
                "year": yr,
                "regime": regime.name,
                "world_pop_billions": round(world_pop, 3),
                "oecd_pop_billions": round(reg_pops["OECD"], 3),
                "dev_ex_ssa_pop_billions": round(reg_pops["Developing_ex_SSA"], 3),
                "ssa_pop_billions": round(reg_pops["Sub_Saharan_Africa"], 3),
                "world_effective_tfr": round(world_weighted_tfr_num / max(1e-9, world_repro_pop), 2),
                "world_median_age": round(_cohort_median_age(world_cohorts), 1),
                "world_share_65_plus_pct": round((pop_65_plus / max(1e-9, world_pop)) * 100.0, 1),
                "oecd_share_65_plus_pct": round(oecd_pop_65_pct, 1),
                "world_share_under_20_pct": round((pop_under_20 / max(1e-9, world_pop)) * 100.0, 1),
                "old_age_dependency_ratio": round(pop_65_plus / max(1e-9, pop_working_20_64), 3),
                "high_tfr_group_share_pct": round((world_hi_pop / max(1e-9, world_pop)) * 100.0, 1)
                if regime.cultural_two_group
                else 0.0,
            }
        )

        # Advance cohorts by 5 years (if not final step)
        if yr < DEMO_YEARS[-1]:
            for reg in reg_list:
                surv = _five_year_survival_probs(reg.base_life_exp_years, mort_red)
                if regime.cultural_two_group:
                    tfr_lo, tfr_hi = _two_group_tfrs(reg)
                    next_lo, _ = _step_leslie(state[reg.name]["low"], tfr_lo, surv)
                    next_hi, _ = _step_leslie(state[reg.name]["high"], tfr_hi, surv)
                    # Intergenerational cultural transmission: (1 - retention) of high-TFR births assimilate to low-TFR group
                    defected_births = next_hi[0] * (1.0 - regime.high_tfr_retention)
                    next_hi[0] -= defected_births
                    next_lo[0] += defected_births
                    state[reg.name]["low"] = next_lo
                    state[reg.name]["high"] = next_hi
                else:
                    tfr_cur = reg.tfr_2026 * (1.0 - tfr_blend) + target_tfr_map[reg.name] * tfr_blend
                    next_all, _ = _step_leslie(state[reg.name]["all"], tfr_cur, surv)
                    state[reg.name]["all"] = next_all

    peak_row = max(timeline, key=lambda r: float(r["world_pop_billions"]))
    row_2056 = next(r for r in timeline if r["year"] == 2056)
    row_2101 = timeline[-1]

    return {
        "regime": regime.name,
        "description": regime.description,
        "summary": {
            "world_pop_2026_b": timeline[0]["world_pop_billions"],
            "world_pop_2056_b": row_2056["world_pop_billions"],
            "world_pop_2101_b": row_2101["world_pop_billions"],
            "peak_pop_b": peak_row["world_pop_billions"],
            "peak_pop_year": peak_row["year"],
            "world_tfr_2101": row_2101["world_effective_tfr"],
            "world_median_age_2101": row_2101["world_median_age"],
            "world_65_plus_pct_2101": row_2101["world_share_65_plus_pct"],
            "oecd_65_plus_pct_2056": row_2056["oecd_share_65_plus_pct"],
            "high_tfr_share_2101_pct": row_2101["high_tfr_group_share_pct"],
        },
        "timeline": timeline,
    }
