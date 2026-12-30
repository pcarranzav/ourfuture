"""Compute and cognitive-labor cost floors.

Separates hardware energy efficiency from algorithmic bit-ops/token scaling, uses
realistic hyperscale non-energy OpEx (4-6% of cluster CapEx), and anchors physical
energy/bit-op against the 300 K Landauer thermodynamic bound.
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
    joules_per_token: float  # IT energy per frontier-2026-equivalent output token (J/token)
    cluster_capex_usd_per_it_w: float  # Total server + DC build CapEx per IT watt ($/W)
    hardware_lifetime_years: float  # Economic depreciation horizon (years)
    wacc: float  # Real cost of capital
    utilization: float  # Average active inference utilization (0..1]
    non_energy_opex_fraction: float  # Annual non-energy OpEx as fraction of CapEx (typically 0.04-0.06)
    tokens_per_human_cog_hour: float = 50_000.0  # Baseline output+reasoning tokens per human-hr
    bit_ops_per_token: float = 3e12  # ~1e11 active FP8/FP4 MACs * ~30 bit-ops/MAC


def compute_inference_economics(spec: ComputeRegimeSpec) -> dict[str, float | str]:
    """Compute bottom-up marginal cost per 1M tokens and per human-equivalent cognitive hour.

    Note: Captures marginal inference cost (hardware + DC CapEx + energy + OpEx), excluding
    upstream frontier training R&D amortization (modeled under market markups in Module 2).
    """
    if spec.pue < 1.0:
        raise ValueError("pue must be >= 1.0")
    if spec.joules_per_token <= 0:
        raise ValueError("joules_per_token must be positive")
    if spec.cluster_capex_usd_per_it_w < 0:
        raise ValueError("cluster_capex_usd_per_it_w must be non-negative")
    if not (0.0 < spec.utilization <= 1.0):
        raise ValueError("utilization must be in (0, 1]")
    if spec.bit_ops_per_token <= 0:
        raise ValueError("bit_ops_per_token must be positive")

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

    # 3. Human-equivalent cognitive work-hour cost (baseline 50k tokens/hr; also report 10x agentic loop)
    usd_per_human_cog_hour = total_usd_per_1m_tokens * (spec.tokens_per_human_cog_hour / 1e6)
    usd_per_heavy_agentic_hour = usd_per_human_cog_hour * 10.0  # 500k tokens/hr with context/verification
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
        "usd_per_heavy_agentic_hour": usd_per_heavy_agentic_hour,
        "cheaper_than_us_human_x": ratio_vs_us_human,
        "cheaper_than_global_human_x": ratio_vs_global_human,
        "j_per_bit_op": j_per_bit_op,
        "landauer_multiple_300k": landauer_multiple,
    }


def default_compute_regimes() -> list[ComputeRegimeSpec]:
    """Progression from 2026 frontier clusters to mature CMOS/photonic floors.

    Decreasing joules_per_token reflects BOTH hardware efficiency (J/bit-op falling ~15x)
    and algorithmic sparsity/distillation (bit_ops_per_token falling ~25x for fixed capability).
    """
    return [
        ComputeRegimeSpec(
            name="2026 Frontier Cluster",
            electricity_usd_per_kwh=0.0784,
            pue=1.20,
            joules_per_token=2.0,
            cluster_capex_usd_per_it_w=45.0,
            hardware_lifetime_years=4.0,
            wacc=0.07,
            utilization=0.60,
            non_energy_opex_fraction=0.05,  # ~$2.25/W-yr realistic hyperscale non-energy OpEx
            bit_ops_per_token=3.0e12,
        ),
        ComputeRegimeSpec(
            name="2035 Specialized Inference ASIC",
            electricity_usd_per_kwh=0.038,
            pue=1.12,
            joules_per_token=0.20,
            cluster_capex_usd_per_it_w=18.0,
            hardware_lifetime_years=4.5,
            wacc=0.06,
            utilization=0.75,
            non_energy_opex_fraction=0.05,
            bit_ops_per_token=8.0e11,
        ),
        ComputeRegimeSpec(
            name="Abundant Solar + Mature Silicon",
            electricity_usd_per_kwh=0.022,  # Co-located solar+BESS datacenter
            pue=1.08,
            joules_per_token=0.05,
            cluster_capex_usd_per_it_w=10.0,  # DC shell+MEP+cooling (~$4/W) + silicon (~$6/W)
            hardware_lifetime_years=5.0,
            wacc=0.05,
            utilization=0.80,
            non_energy_opex_fraction=0.04,
            bit_ops_per_token=3.0e11,
        ),
        ComputeRegimeSpec(
            name="Fusion + Near-Floor Photonic/CMOS",
            electricity_usd_per_kwh=0.016,
            pue=1.05,
            joules_per_token=0.005,
            cluster_capex_usd_per_it_w=6.0,  # Robotic DC shell+cooling (~$3/W) + photonic/CMOS (~$3/W)
            hardware_lifetime_years=5.0,
            wacc=0.04,
            utilization=0.85,
            non_energy_opex_fraction=0.04,
            bit_ops_per_token=1.2e11,  # ~4.2e-14 J/bit-op (~1.5e7x above Landauer; realistic CMOS/photonic)
        ),
    ]
