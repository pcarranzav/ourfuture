"""Food & agriculture physical ceilings ('speed of light') vs. solar/fusion electro-fermentation.

Fixes from v1.0 review:
- Reconciles Solar PV delivered power density with energy.py (18.57 W_e/m^2 instead of 30 W_e/m^2).
- Computes non-solar (fusion/fission) electro-fermentation land area physically from
  (power_per_person / power_density_w_m2) + bioreactor_m2_per_person, setting solar efficiency to None.
- Includes Direct Air Capture (DAC) CO2 energy (~700 kWh/person/yr) & CapEx overhead for synthetic calories.

See docs/decisions-and-assumptions.md entries A-008, A-009.
"""

from __future__ import annotations

from dataclasses import dataclass

from .energy import HOURS_PER_YEAR

KWH_TO_KCAL = 860.42
M2_PER_HECTARE = 10_000.0
KCAL_PER_PERSON_PER_DAY_SUPPLY = 3_000.0  # 2,500 intake + ~20% buffer
KCAL_PER_PERSON_PER_YEAR = KCAL_PER_PERSON_PER_DAY_SUPPLY * 365.0
KWH_FOOD_PER_PERSON_PER_YEAR = KCAL_PER_PERSON_PER_YEAR / KWH_TO_KCAL  # 1,272.63 kWh/person/yr
GLOBAL_CROPLAND_HECTARES = 1.5e9
GLOBAL_AG_LAND_TOTAL_HECTARES = 4.8e9  # Cropland + pasture
REFERENCE_POPULATION_10B = 10e9


@dataclass(frozen=True)
class FoodSystemSpec:
    """Physical and economic parameters for a calorie/nutrition production pathway."""

    name: str
    pathway: str  # "photosynthesis", "solar_electro_fermentation", or "nuclear_electro_fermentation"
    solar_insolation_kwh_m2_yr: float | None  # Annual incident solar energy on land (None for nuclear)
    active_solar_fraction: float | None  # Growing-season canopy fraction (photosynthesis) or 1.0
    conversion_to_edible_efficiency: float | None  # Active sunlight -> edible kcal (photosynthesis only)
    electricity_usd_per_kwh: float
    electric_to_edible_efficiency: float | None  # Electricity -> edible kcal (electro-fermentation)
    dac_kwh_per_person_yr: float = 0.0  # Direct Air Capture CO2 electricity overhead
    energy_land_power_density_w_m2: float | None = None  # Delivered W_e/m^2 from energy.py
    bioreactor_m2_per_person: float = 0.0  # Industrial bioreactor + processing footprint per person
    non_energy_cost_usd_per_person_day: float = 1.0  # Farm/bioreactor CapEx, DAC CapEx, nutrients, logistics


def compute_food_economics(spec: FoodSystemSpec) -> dict[str, float | str | None]:
    """Compute land productivity (people/ha), 10B-person land & power footprint, and $/person/day."""
    if spec.pathway == "photosynthesis":
        if (
            spec.solar_insolation_kwh_m2_yr is None
            or spec.active_solar_fraction is None
            or spec.conversion_to_edible_efficiency is None
        ):
            raise ValueError("photosynthesis pathway requires solar parameters")
        if not (0.0 < spec.active_solar_fraction <= 1.0):
            raise ValueError("active_solar_fraction must be in (0, 1]")
        if not (0.0 < spec.conversion_to_edible_efficiency <= 1.0):
            raise ValueError("conversion_to_edible_efficiency must be in (0, 1]")

        net_annual_eff: float | None = (
            spec.active_solar_fraction * spec.conversion_to_edible_efficiency
        )
        solar_kwh_per_ha_yr = spec.solar_insolation_kwh_m2_yr * M2_PER_HECTARE
        edible_kwh_per_ha_yr = solar_kwh_per_ha_yr * net_annual_eff
        edible_kcal_per_ha_yr = edible_kwh_per_ha_yr * KWH_TO_KCAL
        people_fed_per_ha = edible_kcal_per_ha_yr / KCAL_PER_PERSON_PER_YEAR

        elec_kwh_per_person_yr = 0.0
        energy_cost_usd_per_person_day = 0.0
        power_tw_for_10b = 0.0

    elif spec.pathway in ("solar_electro_fermentation", "nuclear_electro_fermentation"):
        if spec.electric_to_edible_efficiency is None or spec.electric_to_edible_efficiency <= 0:
            raise ValueError("electro_fermentation requires positive electric_to_edible_efficiency")
        if spec.energy_land_power_density_w_m2 is None or spec.energy_land_power_density_w_m2 <= 0:
            raise ValueError("electro_fermentation requires positive energy_land_power_density_w_m2")

        synthesis_kwh_per_person_yr = KWH_FOOD_PER_PERSON_PER_YEAR / spec.electric_to_edible_efficiency
        elec_kwh_per_person_yr = synthesis_kwh_per_person_yr + spec.dac_kwh_per_person_yr
        avg_power_w_per_person = (elec_kwh_per_person_yr * 1000.0) / HOURS_PER_YEAR

        energy_land_m2_per_person = avg_power_w_per_person / spec.energy_land_power_density_w_m2
        total_land_m2_per_person = energy_land_m2_per_person + spec.bioreactor_m2_per_person
        people_fed_per_ha = M2_PER_HECTARE / total_land_m2_per_person
        edible_kcal_per_ha_yr = people_fed_per_ha * KCAL_PER_PERSON_PER_YEAR

        energy_cost_usd_per_person_day = (
            elec_kwh_per_person_yr * spec.electricity_usd_per_kwh
        ) / 365.0
        power_tw_for_10b = (elec_kwh_per_person_yr * REFERENCE_POPULATION_10B) / (HOURS_PER_YEAR * 1e9)

        if spec.pathway == "solar_electro_fermentation" and spec.solar_insolation_kwh_m2_yr:
            solar_kwh_per_ha_yr = spec.solar_insolation_kwh_m2_yr * M2_PER_HECTARE
            net_annual_eff = (people_fed_per_ha * KWH_FOOD_PER_PERSON_PER_YEAR) / solar_kwh_per_ha_yr
        else:
            net_annual_eff = None
    else:
        raise ValueError(f"Unknown pathway: {spec.pathway}")

    hectares_for_10b = REFERENCE_POPULATION_10B / people_fed_per_ha
    pct_of_current_cropland = (hectares_for_10b / GLOBAL_CROPLAND_HECTARES) * 100.0
    total_usd_per_person_day = energy_cost_usd_per_person_day + spec.non_energy_cost_usd_per_person_day

    return {
        "name": spec.name,
        "pathway": spec.pathway,
        "net_solar_to_edible_pct": (net_annual_eff * 100.0) if net_annual_eff is not None else None,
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
    """Compare global cropland baseline, photosynthesis ceilings, and solar/fusion electro-fermentation."""
    return [
        FoodSystemSpec(
            name="Global Avg Cropland (net delivered)",
            pathway="photosynthesis",
            solar_insolation_kwh_m2_yr=1600.0,
            active_solar_fraction=0.40,
            conversion_to_edible_efficiency=0.00112,  # ~6.2 Mkcal/ha/yr delivered to plates
            electricity_usd_per_kwh=0.078,
            electric_to_edible_efficiency=None,
            non_energy_cost_usd_per_person_day=4.50,  # Retail global mixed diet benchmark
        ),
        FoodSystemSpec(
            name="Modern High-Yield Corn (12 t/ha)",
            pathway="photosynthesis",
            solar_insolation_kwh_m2_yr=1600.0,
            active_solar_fraction=0.45,
            conversion_to_edible_efficiency=0.0070,  # ~43.4 Mkcal/ha/yr (~40 ppl/ha)
            electricity_usd_per_kwh=0.078,
            electric_to_edible_efficiency=None,
            non_energy_cost_usd_per_person_day=1.80,  # Bulk wholesale staple + processing/logistics
        ),
        FoodSystemSpec(
            name="Automated Open-Field Crops (Robotic + Bio)",
            pathway="photosynthesis",
            solar_insolation_kwh_m2_yr=1600.0,
            active_solar_fraction=0.48,
            conversion_to_edible_efficiency=0.0180,  # Improved genetics + precision robotic ag (~109 ppl/ha)
            electricity_usd_per_kwh=0.022,
            electric_to_edible_efficiency=None,
            non_energy_cost_usd_per_person_day=1.05,  # Beats synthetic staples on cost & human preference
        ),
        FoodSystemSpec(
            name="C3 Temperate Ceiling (Zhu/Long)",
            pathway="photosynthesis",
            solar_insolation_kwh_m2_yr=1600.0,
            active_solar_fraction=0.50,
            conversion_to_edible_efficiency=0.0253,  # 4.6% biomass * 0.55 harvest index
            electricity_usd_per_kwh=0.022,
            electric_to_edible_efficiency=None,
            non_energy_cost_usd_per_person_day=0.95,
        ),
        FoodSystemSpec(
            name="C4 Temperate Ceiling (Speed of Light)",
            pathway="photosynthesis",
            solar_insolation_kwh_m2_yr=1600.0,
            active_solar_fraction=0.50,
            conversion_to_edible_efficiency=0.0330,  # 6.0% biomass * 0.55 harvest index (~207 ppl/ha)
            electricity_usd_per_kwh=0.022,
            electric_to_edible_efficiency=None,
            non_energy_cost_usd_per_person_day=0.85,
        ),
        FoodSystemSpec(
            name="Solar PV + Fermentation (Backstop / Feed)",
            pathway="solar_electro_fermentation",
            solar_insolation_kwh_m2_yr=2100.0,
            active_solar_fraction=1.0,
            conversion_to_edible_efficiency=None,
            electricity_usd_per_kwh=0.022,  # Co-located flexible sunbelt Solar+BESS
            electric_to_edible_efficiency=0.35,  # ~3,636 kWh/person/yr synthesis
            dac_kwh_per_person_yr=700.0,  # ~400 kg CO2/person/yr via DAC (~1.75 kWh/kg CO2)
            energy_land_power_density_w_m2=18.57,  # Matches energy.py Mature Solar+BESS exactly!
            bioreactor_m2_per_person=2.0,  # Industrial bioreactor + DAC plant area
            non_energy_cost_usd_per_person_day=1.00,  # Bioreactor + DAC CapEx + nutrients + distribution
        ),
        FoodSystemSpec(
            name="Fusion + Fermentation (Backstop / Protein)",
            pathway="nuclear_electro_fermentation",
            solar_insolation_kwh_m2_yr=None,
            active_solar_fraction=None,
            conversion_to_edible_efficiency=None,
            electricity_usd_per_kwh=0.016,
            electric_to_edible_efficiency=0.42,  # ~3,030 kWh/person/yr synthesis
            dac_kwh_per_person_yr=600.0,  # Mature DAC CO2 capture
            energy_land_power_density_w_m2=1800.0,  # Matches energy.py Breakthrough Compact Fusion
            bioreactor_m2_per_person=2.0,  # Bioreactor hall dominates land (~4,484 ppl/ha)
            non_energy_cost_usd_per_person_day=0.60,  # Mature robotic bioreactors + DAC + distribution
        ),
    ]
