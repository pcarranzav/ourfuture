"""Shelter cost decomposition: reproducible structure vs. non-depreciating positional land.

Fixes from v1.0 review:
- Applies CRF(wacc, N) ONLY to depreciating structure & site utilities; applies pure
  opportunity-cost carry (`wacc`) to non-depreciating land (avoiding 40-yr land write-off!).
- Separates physical structure maintenance from fiscal property taxes.
- Explicitly models embodied energy (80-150 MWh_th per 100 m^2 dwelling) and rural site utilities.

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
    site_utilities_usd: float  # Water, sewer/septic, power, road hookup (reproducible)
    land_and_location_usd: float  # Non-reproducible positional land share per unit
    embodied_energy_mwh_th: float = 110.0  # ~4.0 GJ/m^2 * 100 m^2 = 400 GJ ≈ 111 MWh_th
    wacc: float = 0.05
    amortization_years: float = 40.0
    annual_structure_maint_fraction: float = 0.012  # Physical wear & repair on structure only


def compute_shelter_economics(spec: ShelterArchetypeSpec) -> dict[str, float | str]:
    """Compute upfront and monthly economic user cost of shelter (no land depreciation)."""
    if spec.floor_area_m2 <= 0:
        raise ValueError("floor_area_m2 must be positive")
    if spec.land_and_location_usd < 0 or spec.site_utilities_usd < 0:
        raise ValueError("land and utility costs must be non-negative")

    materials_usd = spec.floor_area_m2 * spec.materials_usd_per_m2
    labor_soft_usd = spec.floor_area_m2 * spec.labor_and_soft_usd_per_m2
    structure_usd = materials_usd + labor_soft_usd + spec.site_utilities_usd
    total_upfront_usd = structure_usd + spec.land_and_location_usd

    crf = capital_recovery_factor(spec.wacc, spec.amortization_years)
    # Depreciating physical structure uses CRF(r, N); non-depreciating land uses perpetual carry r
    annual_structure_cost = structure_usd * (crf + spec.annual_structure_maint_fraction)
    annual_land_carry = spec.land_and_location_usd * spec.wacc
    annual_cost_usd = annual_structure_cost + annual_land_carry
    monthly_cost_usd = annual_cost_usd / 12.0

    return {
        "name": spec.name,
        "location_tier": spec.location_tier,
        "regime": spec.regime,
        "materials_usd": materials_usd,
        "labor_soft_usd": labor_soft_usd,
        "site_utilities_usd": spec.site_utilities_usd,
        "structure_usd": structure_usd,
        "land_positional_usd": spec.land_and_location_usd,
        "total_upfront_usd": total_upfront_usd,
        "monthly_structure_usd": annual_structure_cost / 12.0,
        "monthly_land_carry_usd": annual_land_carry / 12.0,
        "monthly_amortized_usd": monthly_cost_usd,
        "positional_land_share_pct": (spec.land_and_location_usd / total_upfront_usd) * 100.0,
        "embodied_energy_mwh_th": spec.embodied_energy_mwh_th,
    }


def default_shelter_archetypes() -> list[ShelterArchetypeSpec]:
    """Compare 2026 OECD & Developing-World baselines vs. robotic construction across location tiers."""
    return [
        # 2026 Developing-World reference (100 m^2 basic masonry/concrete home with local labor;
        # typical occupancy ~5 persons = 20 m^2/person vs. OECD ~2.5 persons = 40 m^2/person)
        ShelterArchetypeSpec(
            name="Developing Rural / Peri-Urban (2026)",
            location_tier="Developing Rural",
            regime="2026 Developing",
            floor_area_m2=100.0,
            materials_usd_per_m2=280.0,
            labor_and_soft_usd_per_m2=200.0,
            site_utilities_usd=5_000.0,
            land_and_location_usd=8_000.0,
            embodied_energy_mwh_th=75.0,
            wacc=0.09,  # Higher real financing cost in developing economies
        ),
        # 2026 OECD / Developed Baseline (100 m^2 modern insulated unit)
        ShelterArchetypeSpec(
            name="OECD Rural / Abundant Land (2026)",
            location_tier="OECD Rural",
            regime="2026 Baseline",
            floor_area_m2=100.0,
            materials_usd_per_m2=550.0,
            labor_and_soft_usd_per_m2=1200.0,
            site_utilities_usd=20_000.0,
            land_and_location_usd=25_000.0,
            wacc=0.07,
        ),
        ShelterArchetypeSpec(
            name="OECD Suburban Metro (2026)",
            location_tier="OECD Suburban",
            regime="2026 Baseline",
            floor_area_m2=100.0,
            materials_usd_per_m2=600.0,
            labor_and_soft_usd_per_m2=1500.0,
            site_utilities_usd=15_000.0,
            land_and_location_usd=250_000.0,
            wacc=0.07,
        ),
        ShelterArchetypeSpec(
            name="Global Prime Urban Core (2026)",
            location_tier="Prime Urban Core",
            regime="2026 Baseline",
            floor_area_m2=100.0,
            materials_usd_per_m2=700.0,
            labor_and_soft_usd_per_m2=2100.0,
            site_utilities_usd=15_000.0,
            land_and_location_usd=1_000_000.0,
            wacc=0.07,
        ),
        # Robotic Abundance (holding positional land constant in real 2026 USD;
        # Module 2 models wealth-driven bidding UP of prime urban land!)
        ShelterArchetypeSpec(
            name="Developing Rural / Peri-Urban (Robotic)",
            location_tier="Developing Rural",
            regime="Robotic Abundance",
            floor_area_m2=100.0,
            materials_usd_per_m2=210.0,
            labor_and_soft_usd_per_m2=110.0,
            site_utilities_usd=4_000.0,
            land_and_location_usd=8_000.0,
            embodied_energy_mwh_th=75.0,
            wacc=0.07,  # +2% developing financing risk premium above OECD 5%
        ),
        ShelterArchetypeSpec(
            name="Abundant-Land Modern Home (Robotic)",
            location_tier="OECD Rural",
            regime="Robotic Abundance",
            floor_area_m2=100.0,
            materials_usd_per_m2=300.0,
            labor_and_soft_usd_per_m2=200.0,
            site_utilities_usd=10_000.0,
            land_and_location_usd=25_000.0,
            wacc=0.05,
        ),
        ShelterArchetypeSpec(
            name="OECD Suburban Metro (Robotic)",
            location_tier="OECD Suburban",
            regime="Robotic Abundance",
            floor_area_m2=100.0,
            materials_usd_per_m2=320.0,
            labor_and_soft_usd_per_m2=240.0,
            site_utilities_usd=8_000.0,
            land_and_location_usd=250_000.0,
            wacc=0.05,
        ),
        ShelterArchetypeSpec(
            name="Global Prime Urban Core (Robotic)",
            location_tier="Prime Urban Core",
            regime="Robotic Abundance",
            floor_area_m2=100.0,
            materials_usd_per_m2=380.0,
            labor_and_soft_usd_per_m2=320.0,
            site_utilities_usd=8_000.0,
            land_and_location_usd=1_000_000.0,
            wacc=0.05,
        ),
    ]
