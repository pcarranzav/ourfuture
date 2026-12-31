"""Module 2: Macroeconomic Production, Prices & Capital Concentration."""

from .bifurcation import BifurcationSpec, solve_three_sector_equilibrium
from .distribution import (
    EconomyWealthProfile,
    RedistributionSpec,
    compute_distribution_outcomes,
    compute_gini,
    default_redistribution_regimes,
    default_wealth_profiles,
)
from .market_structure import MarketStructureSpec, default_market_structures
from .production import (
    EconomyProductionSpec,
    FactorPriceShock,
    default_economy_specs,
    solve_nested_ces_equilibrium,
)
from .scenarios import run_all_module2_scenarios

__all__ = [
    "BifurcationSpec",
    "EconomyProductionSpec",
    "EconomyWealthProfile",
    "FactorPriceShock",
    "MarketStructureSpec",
    "RedistributionSpec",
    "compute_distribution_outcomes",
    "compute_gini",
    "default_economy_specs",
    "default_market_structures",
    "default_redistribution_regimes",
    "default_wealth_profiles",
    "run_all_module2_scenarios",
    "solve_nested_ces_equilibrium",
    "solve_three_sector_equilibrium",
]
