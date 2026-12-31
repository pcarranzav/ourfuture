"""Coupled annual physical & automation transition trajectories (2026–2056).

Bridges Module 1's physical cost floors & 5-year cohort robotics logistic ODE into annual
Module 2 FactorPriceShock sequences for BOTH OECD and Developing economies across three
transition speeds:
  1. Fast_ASI_Fast_Robots      (1.0 yr robot doubling, fast ASI + compact fusion by ~2044)
  2. Baseline_Messy_Middle     (1.5 yr robot doubling, fast cognitive ASI vs. slower robots, solar)
  3. Slow_Constrained_Rollout  (2.5 yr robot doubling, permitting/mineral bottlenecks)

See docs/decisions-and-assumptions.md entry A-021.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ourfuture.module1.robotics import simulate_fleet_buildout
from ourfuture.module2.production import FactorPriceShock

YEARS_TRANSITION = tuple(range(2026, 2057))  # 31 annual steps: 2026..2056 inclusive
GLOBAL_ROBOT_SATURATION_UNITS = 900_000_000.0  # ~900M dexterous robots ≈ 100% physical work-hrs


@dataclass(frozen=True)
class TransitionPathSpec:
    """Parameters governing a 30-year physical & automation rollout trajectory."""

    name: str
    cog_midpoint_year_oecd: float  # Year when 50% of cognitive integration/deployment completes
    cog_steepness: float  # Logistic steepness (yr^-1) for software/cognitive rollout
    robot_doubling_years: float  # Module 1 cohort ODE factory doubling time (yrs)
    energy_midpoint_year: float  # Midpoint of solar/fusion energy cost drop
    energy_target_index_oecd: float  # Long-run energy price index vs 2026 (0.51 solar, 0.22 fusion)
    cog_target_index_oecd: float  # Long-run effective cognitive cost index vs 2026
    phys_target_index_oecd: float  # Long-run effective physical robot cost index vs 2026
    dev_cog_lag_years: float = 1.5  # Open-weight cognitive diffusion lag to Developing economies
    dev_phys_lag_years: float = 4.5  # Physical robot/hardware diffusion lag to Developing economies
    mu_c: float = 2.0  # Transition oligopoly cognitive markup (converging toward 1.5–2.5)
    mu_p: float = 1.4  # Transition robotics ecosystem markup
    description: str = ""


def _logistic_01(t: float, midpoint: float, k: float) -> float:
    """Smooth monotone S-curve in (0, 1) shifted to start near 0 at t=2026."""
    z = max(-40.0, min(40.0, k * (t - midpoint)))
    return 1.0 / (1.0 + math.exp(-z))


def _normalized_s_curve(year: float, midpoint: float, k: float, start_year: float = 2026.0) -> float:
    """Monotone adoption progress in [0, 1], pinned identically to 0.0 at year <= start_year."""
    if year <= start_year:
        return 0.0
    v0 = _logistic_01(start_year, midpoint, k)
    vt = _logistic_01(year, midpoint, k)
    return max(0.0, min(1.0, (vt - v0) / max(1e-9, 1.0 - v0)))


def default_transition_paths() -> list[TransitionPathSpec]:
    """Three canonical 2026–2056 physical rollout speeds."""
    return [
        TransitionPathSpec(
            name="Fast_ASI_Fast_Robots",
            cog_midpoint_year_oecd=2029.0,
            cog_steepness=0.85,
            robot_doubling_years=1.0,
            energy_midpoint_year=2038.0,
            energy_target_index_oecd=0.22,  # Early compact fusion / ultra-cheap solar
            cog_target_index_oecd=0.010,
            phys_target_index_oecd=0.025,
            dev_cog_lag_years=1.5,
            dev_phys_lag_years=3.5,
            mu_c=2.2,
            mu_p=1.45,
            description="Rapid cognitive ASI (2028–2031) paired with 1.0-yr robot factory doubling (saturating ~2042) and early compact fusion.",
        ),
        TransitionPathSpec(
            name="Baseline_Messy_Middle",
            cog_midpoint_year_oecd=2030.5,
            cog_steepness=0.70,
            robot_doubling_years=1.5,
            energy_midpoint_year=2037.0,
            energy_target_index_oecd=0.51,  # Abundant 24/7 firm solar+BESS (no fusion)
            cog_target_index_oecd=0.025,
            phys_target_index_oecd=0.055,
            dev_cog_lag_years=1.5,
            dev_phys_lag_years=4.5,
            mu_c=2.5,
            mu_p=1.50,
            description="Fast cognitive displacement (2029–2034) followed by a 7–14 year physical buildout lag (1.5-yr robot doubling, saturating ~2048).",
        ),
        TransitionPathSpec(
            name="Slow_Constrained_Rollout",
            cog_midpoint_year_oecd=2033.0,
            cog_steepness=0.45,
            robot_doubling_years=2.5,
            energy_midpoint_year=2043.0,
            energy_target_index_oecd=0.68,  # Permitting & mineral bottlenecks keep firm energy higher
            cog_target_index_oecd=0.060,
            phys_target_index_oecd=0.140,
            dev_cog_lag_years=2.0,
            dev_phys_lag_years=6.0,
            mu_c=2.5,
            mu_p=1.50,
            description="Mineral, grid-permitting, and enterprise integration bottlenecks stretch the transition over 25–30 years.",
        ),
    ]


def build_annual_trajectory(
    path: TransitionPathSpec,
    economy: str,
) -> list[dict[str, float | int | str | FactorPriceShock]]:
    """Generate annual 2026–2056 physical & automation state + FactorPriceShock sequence.

    At t=2026, all price indices equal 1.0 identically and markups equal 1.0 (exact Module 2
    baseline calibration); post-2026 markups ramp smoothly with deployment share.
    """
    if economy not in ("OECD", "Developing"):
        raise ValueError(f"Unsupported economy: {economy}")

    # Run Module 1's exact continuous logistic cohort ODE out to 2056 (30 years)
    fleet_rows = simulate_fleet_buildout(
        start_year=2026,
        end_year=2056,
        doubling_time_years=path.robot_doubling_years,
    )
    fleet_by_year = {int(r["year"]): float(r["active_fleet"]) for r in fleet_rows}

    is_dev = economy == "Developing"
    cog_mid = path.cog_midpoint_year_oecd + (path.dev_cog_lag_years if is_dev else 0.0)
    energy_mid = path.energy_midpoint_year + (3.0 if is_dev else 0.0)
    energy_target = min(0.95, path.energy_target_index_oecd * (1.10 if is_dev else 1.0))

    # Developing economies face higher relative machine-to-wage ratios (4$/hr vs 28$/hr physical)
    cog_target = min(0.95, path.cog_target_index_oecd * (1.45 if is_dev else 1.0))
    phys_target = min(0.95, path.phys_target_index_oecd * (2.40 if is_dev else 1.0))

    records: list[dict] = []
    for yr in YEARS_TRANSITION:
        if yr == 2026:
            cog_prog = 0.0
            phys_prog = 0.0
            energy_prog = 0.0
            fleet_units = fleet_by_year[2026]
        else:
            cog_prog = _normalized_s_curve(float(yr), cog_mid, path.cog_steepness)
            energy_prog = _normalized_s_curve(float(yr), energy_mid, 0.35)

            # Physical robot penetration follows Module 1's cohort fleet ODE (lagged for Developing)
            eff_yr = yr - path.dev_phys_lag_years if is_dev else float(yr)
            if eff_yr <= 2026.0:
                fleet_units = fleet_by_year[2026]
            else:
                y_lo = int(math.floor(eff_yr))
                y_hi = min(2056, y_lo + 1)
                frac = eff_yr - y_lo
                f_lo = fleet_by_year.get(y_lo, fleet_by_year[2056])
                f_hi = fleet_by_year.get(y_hi, fleet_by_year[2056])
                fleet_units = f_lo + frac * (f_hi - f_lo)

            # Fleet saturation progress in [0, 1] (normalized so 2026 = 0.0, 900M = 1.0)
            f0 = fleet_by_year[2026]
            phys_prog = max(
                0.0,
                min(1.0, (fleet_units - f0) / max(1.0, GLOBAL_ROBOT_SATURATION_UNITS - f0)),
            )

        # Log-linear interpolation from 1.0 down to target physical cost index as adoption advances
        p_c_phys = math.exp(cog_prog * math.log(cog_target))
        p_p_phys = math.exp(phys_prog * math.log(phys_target))
        p_e = 1.0 + energy_prog * (energy_target - 1.0)

        # Upstream markups ramp smoothly from 1.0 (calibrated 2026 baseline) to transition oligopoly
        mu_c = 1.0 + cog_prog * (path.mu_c - 1.0)
        mu_p = 1.0 + phys_prog * (path.mu_p - 1.0)

        shock = FactorPriceShock(
            name=f"{path.name}_{yr}",
            p_c_phys=p_c_phys,
            p_p_phys=p_p_phys,
            p_e=p_e,
            mu_c=mu_c,
            mu_p=mu_p,
        )

        records.append(
            {
                "year": yr,
                "economy": economy,
                "path": path.name,
                "cog_adoption_pct": round(cog_prog * 100.0, 2),
                "phys_robot_saturation_pct": round(phys_prog * 100.0, 2),
                "global_robot_fleet_millions": round(fleet_units / 1e6, 2),
                "p_c_phys": round(p_c_phys, 5),
                "p_p_phys": round(p_p_phys, 5),
                "p_e": round(p_e, 4),
                "mu_c": round(mu_c, 3),
                "mu_p": round(mu_p, 3),
                "shock": shock,
            }
        )
    return records
