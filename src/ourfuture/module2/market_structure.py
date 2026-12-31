"""Market-structure regimes: Singleton vs. Oligopoly vs. Commoditized Intelligence.

Models upstream AI and robotics market power via Cournot/Lerner markups (mu >= 1.0)
and quantifies the Rent-Shifting Theorem: commoditizing AI eliminates monopoly rents
and expands real output, while shifting surplus rents to scarce complements (land,
energy, and physical capital).
See docs/decisions-and-assumptions.md entry A-017.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MarketStructureSpec:
    """Upstream market-power parameters for frontier AI and robotics supply."""

    name: str
    effective_competitors: int  # N_eff: 1 (Singleton), 3 (Oligopoly), 15+ (Commoditized)
    mu_c: float  # Price / marginal-cost markup on frontier AI cognition (>= 1.0)
    mu_p: float  # Price / marginal-cost markup on robotics ecosystems (>= 1.0)
    description: str


def default_market_structures() -> list[MarketStructureSpec]:
    """Three canonical upstream market-structure regimes."""
    return [
        MarketStructureSpec(
            name="Commoditized_Multipolar",
            effective_competitors=15,
            mu_c=1.10,  # Bertrand competition + strong open weights (~9% gross margin)
            mu_p=1.15,  # Automotive-scale competitive robotics manufacturing
            description="Open-weight parity + intense multi-lab competition; intelligence priced near marginal compute cost.",
        ),
        MarketStructureSpec(
            name="Oligopoly_Frontier_Labs",
            effective_competitors=3,
            mu_c=2.50,  # 3-5 frontier labs / US-China duopoly (~60% gross margin funding R&D)
            mu_p=1.50,  # Concentrated actuator/foundation-model robotics oligopoly
            description="A handful of frontier labs or a US-China duopoly maintain durable pricing power.",
        ),
        MarketStructureSpec(
            name="Singleton_Monopoly",
            effective_competitors=1,
            mu_c=10.0,  # Decisive strategic advantage / state-captured monopoly (90% margin)
            mu_p=3.00,  # Vertically integrated robotics licensing monopoly
            description="Single dominant principal (corporate or state-fused) pulls the ladder behind it and extracts steep rents.",
        ),
    ]
