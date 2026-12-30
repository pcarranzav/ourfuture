"""Shelter cost decomposition: reproducible physical structure vs. positional land.

See docs/decisions-and-assumptions.md entry A-010.
"""

from __future__ import annotations

from dataclasses import dataclass

from .energy import capital_recovery_factor


@dataclass(frozen=True)
class ShelterArchetypeSpec:
    """Cost breakdown for a standardized 100 m^2 residential unit."""

    name: str
    location_tier: str  # "Rural / New City", "Suburban Metro", "Prime Urban Core"
    regime: str  # "2026 Baseline" or "Robotic Abundance"
    floor_area_m2: float
    materials_usd_per_m2: float
    labor_and_soft_usd_per_m2: float
    land_and_location_usd: float  # Non-reproducible positional land share per unit
    wacc: float = 0.05
    amortization_years: float = 40.0
    annual_maint_tax_fraction: float = 0.015


def compute_shelter_economics(spec: ShelterArchetypeSpec) -> dict[str, float | str]:
    """Compute upfront and monthly amortized shelter cost and positional-land share."""
    materials_usd = spec.floor_area_m2 * spec.materials_usd_per_m2
    labor_soft_usd = spec.floor_area_m2 * spec.labor_and_soft_usd_per_m2
    structure_usd = materials_usd + labor_soft_usd
    total_upfront_usd = structure_usd + spec.land_and_location_usd

    crf = capital_recovery_factor(spec.wacc, spec.amortization_years)
    annual_cost_usd = total_upfront_usd * crf + structure_usd * spec.annual_maint_tax_fraction
    monthly_cost_usd = annual_cost_usd / 12.0

    return {
        "name": spec.name,
        "location_tier": spec.location_tier,
        "regime": spec.regime,
        "materials_usd": materials_usd,
        "labor_soft_usd": labor_soft_usd,
        "structure_usd": structure_usd,
        "land_positional_usd": spec.land_and_location_usd,
        "total_upfront_usd": total_upfront_usd,
        "monthly_amortized_usd": monthly_cost_usd,
        "positional_land_share_pct": (spec.land_and_location_usd / total_upfront_usd) * 100.0,
    }


def default_shelter_archetypes() -> list[ShelterArchetypeSpec]:
    """Compare 2026 baseline vs. robotic construction across three location tiers."""
    return [
        # 2026 Baseline (100 m^2 unit)
        ShelterArchetypeSpec(
            name="Rural / Abundant Land (2026)",
            location_tier="Rural / New City",
            regime="2026 Baseline",
            floor_area_m2=100.0,
            materials_usd_per_m2=550.0,
            labor_and_soft_usd_per_m2=1200.0,
            land_and_location_usd=25_000.0,
        ),
        ShelterArchetypeSpec(
            name="Suburban Metro (2026)",
            location_tier="Suburban Metro",
            regime="2026 Baseline",
            floor_area_m2=100.0,
            materials_usd_per_m2=600.0,
            labor_and_soft_usd_per_m2=1500.0,
            land_and_location_usd=250_000.0,
        ),
        ShelterArchetypeSpec(
            name="Prime Urban Core (2026)",
            location_tier="Prime Urban Core",
            regime="2026 Baseline",
            floor_area_m2=100.0,
            materials_usd_per_m2=700.0,
            labor_and_soft_usd_per_m2=2100.0,
            land_and_location_usd=1_000_000.0,
        ),
        # Robotic Abundance (holding positional land constant at real 2026 value;
        # Module 2 will model wealth-driven bidding UP of prime land!)
        ShelterArchetypeSpec(
            name="Rural / Abundant Land (Robotic)",
            location_tier="Rural / New City",
            regime="Robotic Abundance",
            floor_area_m2=100.0,
            materials_usd_per_m2=300.0,
            labor_and_soft_usd_per_m2=200.0,
            land_and_location_usd=25_000.0,
        ),
        ShelterArchetypeSpec(
            name="Suburban Metro (Robotic)",
            location_tier="Suburban Metro",
            regime="Robotic Abundance",
            floor_area_m2=100.0,
            materials_usd_per_m2=320.0,
            labor_and_soft_usd_per_m2=240.0,
            land_and_location_usd=250_000.0,
        ),
        ShelterArchetypeSpec(
            name="Prime Urban Core (Robotic)",
            location_tier="Prime Urban Core",
            regime="Robotic Abundance",
            floor_area_m2=100.0,
            materials_usd_per_m2=380.0,
            labor_and_soft_usd_per_m2=320.0,
            land_and_location_usd=1_000_000.0,
        ),
    ]
