"""Module 1: Physical Cost Floors ('Speed of Light' Ceilings)."""

from .compute import ComputeRegimeSpec, compute_inference_economics, default_compute_regimes
from .energy import (
    EnergySourceSpec,
    compute_lcoe,
    compute_solar_bess_firming_usd_per_kwh,
    default_energy_sources,
    max_electric_tw_for_warming,
    max_power_tw_for_warming,
    solar_albedo_waste_heat_ratio,
    waste_heat_warming_k,
)
from .food import FoodSystemSpec, compute_food_economics, default_food_systems
from .robotics import (
    CROSS_PILLAR_COPPER_MT_YR,
    RobotRegimeSpec,
    compute_mineral_bottlenecks,
    compute_robot_hourly_cost,
    default_robot_regimes,
    simulate_fleet_buildout,
)
from .scenarios import compute_sensitivity_bands, run_all_scenarios
from .shelter import ShelterArchetypeSpec, compute_shelter_economics, default_shelter_archetypes
from .water import WaterSystemSpec, compute_water_economics, default_water_systems

__all__ = [
    "CROSS_PILLAR_COPPER_MT_YR",
    "ComputeRegimeSpec",
    "EnergySourceSpec",
    "FoodSystemSpec",
    "RobotRegimeSpec",
    "ShelterArchetypeSpec",
    "WaterSystemSpec",
    "compute_food_economics",
    "compute_inference_economics",
    "compute_lcoe",
    "compute_mineral_bottlenecks",
    "compute_robot_hourly_cost",
    "compute_sensitivity_bands",
    "compute_shelter_economics",
    "compute_solar_bess_firming_usd_per_kwh",
    "compute_water_economics",
    "default_compute_regimes",
    "default_energy_sources",
    "default_food_systems",
    "default_robot_regimes",
    "default_shelter_archetypes",
    "default_water_systems",
    "max_electric_tw_for_warming",
    "max_power_tw_for_warming",
    "run_all_scenarios",
    "simulate_fleet_buildout",
    "solar_albedo_waste_heat_ratio",
    "waste_heat_warming_k",
]
