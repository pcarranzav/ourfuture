"""Module 1: Physical Cost Floors ('Speed of Light' Ceilings)."""

from .compute import ComputeRegimeSpec, compute_inference_economics, default_compute_regimes
from .energy import (
    EnergySourceSpec,
    compute_lcoe,
    default_energy_sources,
    max_power_tw_for_warming,
    waste_heat_warming_k,
)
from .food import FoodSystemSpec, compute_food_economics, default_food_systems
from .robotics import (
    RobotRegimeSpec,
    compute_mineral_bottlenecks,
    compute_robot_hourly_cost,
    default_robot_regimes,
    simulate_fleet_buildout,
)
from .scenarios import run_all_scenarios
from .shelter import ShelterArchetypeSpec, compute_shelter_economics, default_shelter_archetypes

__all__ = [
    "ComputeRegimeSpec",
    "EnergySourceSpec",
    "FoodSystemSpec",
    "RobotRegimeSpec",
    "ShelterArchetypeSpec",
    "compute_food_economics",
    "compute_inference_economics",
    "compute_lcoe",
    "compute_mineral_bottlenecks",
    "compute_robot_hourly_cost",
    "compute_shelter_economics",
    "default_compute_regimes",
    "default_energy_sources",
    "default_food_systems",
    "default_robot_regimes",
    "default_shelter_archetypes",
    "max_power_tw_for_warming",
    "run_all_scenarios",
    "simulate_fleet_buildout",
    "waste_heat_warming_k",
]
