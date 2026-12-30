"""Food & agriculture physical ceilings ('speed of light') vs. solar-to-food paradigm shift.

Explicitly models annual insolation, growing-season active canopy fraction (crops only
harvest ~40-55% of annual sunlight, whereas solar PV harvests 100% year-round),
photosynthetic conversion efficiency (Zhu, Long & Ort 2008/2010), and edible harvest index.
See docs/decisions-and-assumptions.md entries A-008, A-009.
"""

from __future__ import annotations

from dataclasses import dataclass

KWH_TO_KCAL = 860.42
M2_PER_HECTARE = 10_000.0
KCAL_PER_PERSON_PER_DAY_SUPPLY = 3_000.0  # 2,500 intake + ~20% buffer
KCAL_PER_PERSON_PER_YEAR = KCAL_PER_PERSON_PER_DAY_SUPPLY * 365.0
KWH_FOOD_PER_PERSON_PER_YEAR = KCAL_PER_PERSON_PER_YEAR / KWH_TO_KCAL
GLOBAL_CROPLAND_HECTARES = 1.5e9
GLOBAL_AG_LAND_TOTAL_HECTARES = 4.8e9  # Cropland + pasture
REFERENCE_POPULATION_10B = 10e9


@dataclass(frozen=True)
class FoodSystemSpec:
    """Physical and economic parameters for a calorie/nutrition production pathway."""

    name: str
    pathway: str  # "photosynthesis" or "electro_fermentation"
    solar_insolation_kwh_m2_yr: float  # Annual incident solar energy on land
    active_solar_fraction: float  # Fraction of annual sunlight intercepted (growing season vs 1.0 PV)
    conversion_to_edible_efficiency: float  # Active intercepted sunlight -> edible kcal
    electricity_usd_per_kwh: float  # Relevant for electro-fermentation / synthetic
    electric_to_edible_efficiency: float | None  # None for pure open-field photosynthesis
    non_energy_cost_usd_per_person_day: float  # Bioreactor/farm CapEx, nutrients, processing, logistics


def compute_food_economics(spec: FoodSystemSpec) -> dict[str, float | str]:
    """Compute land productivity (kcal/ha/yr, people/ha), 10B-person land footprint, and $/person/day."""
    if not (0.0 < spec.active_solar_fraction <= 1.0):
        raise ValueError("active_solar_fraction must be in (0, 1]")
    if not (0.0 < spec.conversion_to_edible_efficiency <= 1.0):
        raise ValueError("conversion_to_edible_efficiency must be in (0, 1]")

    net_annual_eff = spec.active_solar_fraction * spec.conversion_to_edible_efficiency
    solar_kwh_per_ha_yr = spec.solar_insolation_kwh_m2_yr * M2_PER_HECTARE
    edible_kwh_per_ha_yr = solar_kwh_per_ha_yr * net_annual_eff
    edible_kcal_per_ha_yr = edible_kwh_per_ha_yr * KWH_TO_KCAL

    people_fed_per_ha = edible_kcal_per_ha_yr / KCAL_PER_PERSON_PER_YEAR
    hectares_for_10b = REFERENCE_POPULATION_10B / people_fed_per_ha
    pct_of_current_cropland = (hectares_for_10b / GLOBAL_CROPLAND_HECTARES) * 100.0

    if spec.pathway == "electro_fermentation":
        if spec.electric_to_edible_efficiency is None or spec.electric_to_edible_efficiency <= 0:
            raise ValueError("electro_fermentation requires positive electric_to_edible_efficiency")
        elec_kwh_per_person_yr = KWH_FOOD_PER_PERSON_PER_YEAR / spec.electric_to_edible_efficiency
        energy_cost_usd_per_person_day = (
            elec_kwh_per_person_yr * spec.electricity_usd_per_kwh
        ) / 365.0
        power_tw_for_10b = (elec_kwh_per_person_yr * REFERENCE_POPULATION_10B) / (8760.0 * 1e9)
    else:
        elec_kwh_per_person_yr = 0.0
        energy_cost_usd_per_person_day = 0.0
        power_tw_for_10b = 0.0

    total_usd_per_person_day = energy_cost_usd_per_person_day + spec.non_energy_cost_usd_per_person_day

    return {
        "name": spec.name,
        "pathway": spec.pathway,
        "net_solar_to_edible_pct": net_annual_eff * 100.0,
        "edible_mkcal_per_ha_yr": edible_kcal_per_ha_yr / 1e6,
        "people_fed_per_ha": people_fed_per_ha,
        "hectares_for_10b_millions": hectares_for_10b / 1e6,
        "pct_of_current_cropland_for_10b": pct_of_current_cropland,
        "elec_kwh_per_person_yr": elec_kwh_per_person_yr,
        "power_tw_for_10b": power_tw_for_10b,
        "energy_usd_per_person_day": energy_cost_usd_per_person_day,
        "non_energy_usd_per_person_day": spec.non_energy_cost_usd_per_person_day,
        "total_usd_per_person_day": total_usd_per_person_day,
    }


def default_food_systems() -> list[FoodSystemSpec]:
    """Compare global cropland baseline, photosynthesis ceiling, and solar/fusion electro-fermentation."""
    return [
        FoodSystemSpec(
            name="Global Avg Cropland (net delivered)",
            pathway="photosynthesis",
            solar_insolation_kwh_m2_yr=1600.0,
            active_solar_fraction=0.40,
            # Effective net delivered to human plates after livestock feed & post-harvest loss (~6.2 Mkcal/ha/yr)
            conversion_to_edible_efficiency=0.00112,
            electricity_usd_per_kwh=0.078,
            electric_to_edible_efficiency=None,
            non_energy_cost_usd_per_person_day=4.50,
        ),
        FoodSystemSpec(
            name="Modern High-Yield Corn (12 t/ha)",
            pathway="photosynthesis",
            solar_insolation_kwh_m2_yr=1600.0,
            active_solar_fraction=0.45,  # ~4-5 month temperate growing season canopy
            # ~1.4% growing-season biomass * 0.50 harvest index = 0.70% (~43.4 Mkcal/ha/yr)
            conversion_to_edible_efficiency=0.0070,
            electricity_usd_per_kwh=0.078,
            electric_to_edible_efficiency=None,
            non_energy_cost_usd_per_person_day=1.80,
        ),
        FoodSystemSpec(
            name="C3 Photosynthesis Ceiling (Zhu/Long)",
            pathway="photosynthesis",
            solar_insolation_kwh_m2_yr=1600.0,
            active_solar_fraction=0.50,
            # 4.6% max C3 biomass * 0.55 harvest index = 2.53%
            conversion_to_edible_efficiency=0.0253,
            electricity_usd_per_kwh=0.023,
            electric_to_edible_efficiency=None,
            non_energy_cost_usd_per_person_day=1.20,
        ),
        FoodSystemSpec(
            name="C4 Photosynthesis Ceiling (Speed of Light)",
            pathway="photosynthesis",
            solar_insolation_kwh_m2_yr=1600.0,
            active_solar_fraction=0.50,
            # 6.0% max C4 biomass * 0.55 harvest index = 3.30% (~227 Mkcal/ha/yr; ~5x current corn, ~2.5x world record)
            conversion_to_edible_efficiency=0.0330,
            electricity_usd_per_kwh=0.023,
            electric_to_edible_efficiency=None,
            non_energy_cost_usd_per_person_day=1.00,
        ),
        FoodSystemSpec(
            name="Solar PV + Electro-Fermentation (Mature)",
            pathway="electro_fermentation",
            solar_insolation_kwh_m2_yr=2100.0,  # Arid/sunbelt non-arable land, 365 days/yr!
            active_solar_fraction=1.0,
            # 25% PV * 0.50 ground-coverage ratio * 35% electric-to-edible = 4.375% year-round!
            conversion_to_edible_efficiency=0.04375,
            electricity_usd_per_kwh=0.023,
            electric_to_edible_efficiency=0.35,
            non_energy_cost_usd_per_person_day=0.85,
        ),
        FoodSystemSpec(
            name="Fusion + Precision Fermentation (Post-Scarcity)",
            pathway="electro_fermentation",
            solar_insolation_kwh_m2_yr=2100.0,
            active_solar_fraction=1.0,
            # Compact fusion + vertical bioreactors decouple food from land (~35% solar-equiv land density)
            conversion_to_edible_efficiency=0.35,
            electricity_usd_per_kwh=0.014,
            electric_to_edible_efficiency=0.42,
            non_energy_cost_usd_per_person_day=0.45,
        ),
    ]
