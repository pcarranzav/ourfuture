"""Market-structure regimes: API-Markup vs. Vertically Integrated / Buyout AI.

Models two distinct dimensions of upstream AI and robotics market power:
1. **API-Markup channel** (Cournot/Lerner markups mu >= 1.0 on external buyers):
   Quantifies the Rent-Shifting Theorem — flat monopoly markups suppress real abundance
   via deadweight loss while still leaving scarce-complement rents with external owners.
2. **Vertical Integration & Balance-Sheet Buyout channel** ("Eats the Economy"):
   Instead of charging flat API markups that choke off output, a Singleton (or vertical
   oligopoly conglomerates) deploys ASI internally near marginal cost (eliminating double
   marginalization) while absorbing productive capital (capital_absorption_share) and
   scarce-complement land/assets (land_absorption_share) onto frontier-owner balance sheets.

See docs/decisions-and-assumptions.md entry A-017.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MarketStructureSpec:
    """Upstream market-power & vertical-buyout parameters for AI and robotics supply."""

    name: str
    effective_competitors: int  # N_eff: 1 (Singleton), 3 (Oligopoly), 15+ (Commoditized)
    mu_c: float  # Effective shadow/API markup on frontier AI cognition (>= 1.0)
    mu_p: float  # Effective shadow/API markup on robotics ecosystems (>= 1.0)
    description: str
    integration_mode: str = "api_markup"  # "api_markup" or "vertical_buyout"
    capital_absorption_share: float = 0.0  # Fraction of AI/robot/energy capital absorbed by frontier labs
    land_absorption_share: float = 0.0  # Fraction of commercial/positional land absorbed by frontier labs


def default_market_structures() -> list[MarketStructureSpec]:
    """Five market-structure regimes: 3 API-markup baselines + 2 vertical-buyout counterparts.

    Note on Commoditized Open-Weight AI: when frontier weights are freely reproducible at ~1.1x
    marginal compute cost, no single AI lab can extract intelligence rents to buy out the economy
    (capital_absorption_share = 0, land_absorption_share = 0); scale economies instead accrue to
    broad incumbent capital and land owners via empirical WID wealth shares.
    """
    return [
        MarketStructureSpec(
            name="Commoditized_Multipolar",
            effective_competitors=15,
            mu_c=1.10,  # Bertrand competition + strong open weights (~9% gross margin)
            mu_p=1.15,  # Automotive-scale competitive robotics manufacturing
            description="Open-weight parity + intense multi-lab competition; intelligence priced near marginal compute cost, preventing single-lab buyout.",
            integration_mode="api_markup",
            capital_absorption_share=0.0,
            land_absorption_share=0.0,
        ),
        MarketStructureSpec(
            name="Oligopoly_Frontier_Labs",
            effective_competitors=3,
            mu_c=2.50,  # 3-5 frontier labs / US-China duopoly (~60% gross margin funding R&D)
            mu_p=1.50,  # Concentrated actuator/foundation-model robotics oligopoly
            description="A handful of frontier labs sell API intelligence & robotics at durable markups without buying out downstream capital.",
            integration_mode="api_markup",
            capital_absorption_share=0.0,
            land_absorption_share=0.0,
        ),
        MarketStructureSpec(
            name="Oligopoly_Vertical_Conglomerates",
            effective_competitors=3,
            mu_c=1.35,  # Internal ASI deployment avoids flat API double marginalization
            mu_p=1.25,  # Vertically integrated robot fleets & hyperscale factories
            description="3-5 vertically integrated hyperscaler-robotic conglomerates deploy ASI internally near cost and absorb ~45% of productive capital and ~20% of land, while rival competition limits full takeover.",
            integration_mode="vertical_buyout",
            capital_absorption_share=0.45,
            land_absorption_share=0.20,
        ),
        MarketStructureSpec(
            name="Singleton_Monopoly",
            effective_competitors=1,
            mu_c=10.0,  # Flat API monopoly markup (90% gross margin, heavy deadweight loss)
            mu_p=3.00,  # Steep robotics licensing markup
            description="Pure API-markup Singleton: charges 10x flat pricing, choking ~50% of OECD abundance while leaving land and capital owned externally.",
            integration_mode="api_markup",
            capital_absorption_share=0.0,
            land_absorption_share=0.0,
        ),
        MarketStructureSpec(
            name="Singleton_Vertical_Buyout",
            effective_competitors=1,
            mu_c=1.15,  # Internal 1x deployment / equity-for-intelligence avoids flat deadweight loss
            mu_p=1.20,  # Direct vertically integrated robotic production
            description="Vertically integrated 'Eats the Economy' Singleton: deploys ASI internally near marginal cost (unlocking near-frontier abundance) while outcompeting incumbents and buying up ~75% of productive capital and ~45% of land/scarce complements.",
            integration_mode="vertical_buyout",
            capital_absorption_share=0.75,
            land_absorption_share=0.45,
        ),
    ]
