"""Compute and cognitive-labor cost floors.

Connects physical energy/hardware parameters to $/1M tokens and $/human-equivalent
cognitive work-hour, anchored against the Landauer thermodynamic limit.
See docs/decisions-and-assumptions.md entries A-004, A-005.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .energy import HOURS_PER_YEAR, capital_recovery_factor

K_BOLTZMANN_J_PER_K = 1.380649e-23
SECONDS_PER_YEAR = HOURS_PER_YEAR * 3600.0
JOULES_PER_KWH = 3.6e6
LANDAUER_J_PER_BIT_300K = K_BOLTZMANN_J_PER_K * 300.0 * math.log(2.0)

# Reference human cognitive wage benchmarks (2026 USD/hr, fully loaded)
HUMAN_COGNITIVE_WAGE_US_USD_HR = 55.0
HUMAN_COGNITIVE_WAGE_GLOBAL_MEDIAN_USD_HR = 12.0


@dataclass(frozen=True)
class ComputeRegimeSpec:
    """Bottom-up hardware and energy parameters for AI inference."""

    name: str
    electricity_usd_per_kwh: float
    pue: float  # Datacenter Power Usage Effectiveness (>= 1.0)
    joules_per_token: float  # IT energy per frontier-equivalent output token (J/token)
    cluster_capex_usd_per_it_w: float  # Total server + DC build CapEx per IT watt ($/W)
    hardware_lifetime_years: float  # Economic depreciation horizon (years)
    wacc: float  # Real cost of capital
    utilization: float  # Average active inference utilization (0..1]
    non_energy_opex_fraction: float  # Annual non-energy OpEx as fraction of CapEx
    tokens_per_human_cog_hour: float = 50_000.0  # Output + reasoning tokens per human-hr
    bit_ops_per_token: float = 1e11  # Approximate bit operations per token (for Landauer ratio)


def compute_inference_economics(spec: ComputeRegimeSpec) -> dict[str, float | str]:
    """Compute bottom-up marginal cost per 1M tokens and per human-equivalent cognitive hour."""
    if spec.pue < 1.0:
        raise ValueError("pue must be >= 1.0")
    if spec.joules_per_token <= 0:
        raise ValueError("joules_per_token must be positive")
    if not (0.0 < spec.utilization <= 1.0):
        raise ValueError("utilization must be in (0, 1]")

    # 1. Energy cost per 1M tokens
    facility_j_per_token = spec.joules_per_token * spec.pue
    kwh_per_1m_tokens = (1e6 * facility_j_per_token) / JOULES_PER_KWH
    energy_usd_per_1m_tokens = kwh_per_1m_tokens * spec.electricity_usd_per_kwh

    # 2. Hardware + datacenter CapEx & non-energy OpEx per 1M tokens
    crf = capital_recovery_factor(spec.wacc, spec.hardware_lifetime_years)
    annual_fixed_usd_per_it_w = spec.cluster_capex_usd_per_it_w * (
        crf + spec.non_energy_opex_fraction
    )
    delivered_it_j_per_w_yr = spec.utilization * SECONDS_PER_YEAR
    capex_opex_usd_per_it_j = annual_fixed_usd_per_it_w / delivered_it_j_per_w_yr
    hardware_usd_per_1m_tokens = capex_opex_usd_per_it_j * (1e6 * spec.joules_per_token)

    total_usd_per_1m_tokens = energy_usd_per_1m_tokens + hardware_usd_per_1m_tokens

    # 3. Human-equivalent cognitive work-hour cost
    usd_per_human_cog_hour = total_usd_per_1m_tokens * (spec.tokens_per_human_cog_hour / 1e6)
    ratio_vs_us_human = HUMAN_COGNITIVE_WAGE_US_USD_HR / usd_per_human_cog_hour
    ratio_vs_global_human = HUMAN_COGNITIVE_WAGE_GLOBAL_MEDIAN_USD_HR / usd_per_human_cog_hour

    # 4. Thermodynamic distance from Landauer limit
    j_per_bit_op = spec.joules_per_token / spec.bit_ops_per_token
    landauer_multiple = j_per_bit_op / LANDAUER_J_PER_BIT_300K

    return {
        "name": spec.name,
        "kwh_per_1m_tokens": kwh_per_1m_tokens,
        "energy_usd_per_1m_tokens": energy_usd_per_1m_tokens,
        "hardware_usd_per_1m_tokens": hardware_usd_per_1m_tokens,
        "total_usd_per_1m_tokens": total_usd_per_1m_tokens,
        "energy_share_of_cost": energy_usd_per_1m_tokens / total_usd_per_1m_tokens,
        "usd_per_human_cog_hour": usd_per_human_cog_hour,
        "cheaper_than_us_human_x": ratio_vs_us_human,
        "cheaper_than_global_human_x": ratio_vs_global_human,
        "j_per_bit_op": j_per_bit_op,
        "landauer_multiple_300k": landauer_multiple,
    }


def default_compute_regimes() -> list[ComputeRegimeSpec]:
    """Progression from 2026 frontier clusters to mature CMOS/photonic floors."""
    return [
        ComputeRegimeSpec(
            name="2026 Frontier Cluster",
            electricity_usd_per_kwh=0.078,
            pue=1.20,
            joules_per_token=2.0,
            cluster_capex_usd_per_it_w=45.0,
            hardware_lifetime_years=4.0,
            wacc=0.08,
            utilization=0.60,
            non_energy_opex_fraction=0.15,
        ),
        ComputeRegimeSpec(
            name="2035 Specialized Inference ASIC",
            electricity_usd_per_kwh=0.040,
            pue=1.12,
            joules_per_token=0.20,
            cluster_capex_usd_per_it_w=16.0,
            hardware_lifetime_years=4.5,
            wacc=0.06,
            utilization=0.75,
            non_energy_opex_fraction=0.12,
        ),
        ComputeRegimeSpec(
            name="Abundant Solar + Mature Silicon",
            electricity_usd_per_kwh=0.023,
            pue=1.08,
            joules_per_token=0.05,
            cluster_capex_usd_per_it_w=8.0,
            hardware_lifetime_years=5.0,
            wacc=0.05,
            utilization=0.80,
            non_energy_opex_fraction=0.10,
        ),
        ComputeRegimeSpec(
            name="Fusion + Near-Floor Photonic/CMOS",
            electricity_usd_per_kwh=0.014,
            pue=1.05,
            joules_per_token=0.005,
            cluster_capex_usd_per_it_w=3.5,
            hardware_lifetime_years=5.0,
            wacc=0.04,
            utilization=0.85,
            non_energy_opex_fraction=0.08,
        ),
    ]
