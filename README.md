# ourfuture

**First-principles modeling and simulation of post-singularity economic, physical, and game-theoretic futures.**

This open research project explores how artificial superintelligence (ASI), robotics, and energy breakthroughs could reshape prices, wages, capital concentration, demographics, social contracts, and international power over the next **20–30 years** (transition + early post-singularity) and beyond (**50–100+ years**).

Every modeling assumption and structural choice is tracked openly—with explicit `Human` / `Agent` / `Joint` attribution—in [docs/decisions-and-assumptions.md](docs/decisions-and-assumptions.md).

---

## Research Roadmap

| Module | Topic | Status | Key Output |
|---|---|---|---|
| **Module 1** | **Physical Cost Floors ("Speed of Light" Ceilings)** — Energy, waste heat, compute, robotics BOM & buildout lag, food photosynthesis vs. fermentation, shelter vs. positional land | **Complete (v1)** | [Module 1 Report](docs/module1-physical-floors.md), [summary.json](results/module1/summary.json) |
| **Module 2** | **Macroeconomic Production, Prices & Capital Concentration** — Nested CES production, Singleton vs. Oligopoly vs. Commoditized AI, deflation of necessities vs. inflation of positional goods, "chess economy" | *Planned* | — |
| **Module 3** | **Transition Dynamics & Demographics** — 5–15 yr cognitive-vs-physical automation gap, capital buildout shocks, fertility & radical longevity | *Planned* | — |
| **Module 4** | **Game Theory, Social Contracts & Geopolitics** — UBI vs. Universal Basic Equity vs. patronage equilibria; Frontier vs. Resource-Rich vs. Labor-Abundant nations | *Planned* | — |

See [docs/plans/2026-12-30-roadmap-and-module1.md](docs/plans/2026-12-30-roadmap-and-module1.md) for the full design plan.

---

## Snapshot of Module 1 Findings

| Scenario | Firm Energy | Cognitive Labor (equiv.) | Physical Robot Labor (equiv.) | Food Supply | Basic Material Basket* |
|---|---:|---:|---:|---:|---:|
| **Baseline (2026)** | \$0.078/kWh | \$0.11/hr | \$19.40/hr | \$1.80/day | \$1,283/mo |
| **Constrained Transition** | \$0.056/kWh | \$0.0059/hr | \$2.84/hr | \$1.40/day | \$814/mo |
| **Abundant Solar (No Fusion)** | \$0.023/kWh | \$0.00028/hr | \$0.68/hr | \$1.08/day | \$471/mo |
| **Fusion / Post-Scarcity** | \$0.014/kWh | \$0.00001/hr | \$0.17/hr | \$0.57/day | \$366/mo |

*\*Basic Material Basket = 30 days of 3,000 kcal/day food + 100 m² dwelling on abundant/rural land + 500 kWh/month electricity (2026 USD). Prime urban housing remains 78%–95% positional land.*

![Cognitive and Physical Labor Cost Floors](docs/figures/fig2_labor_cost_floors.png)

Read the full analysis and all four figures in [docs/module1-physical-floors.md](docs/module1-physical-floors.md).

---

## Quickstart

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/):

```bash
uv sync                               # Install dependencies
uv run pytest                         # Run unit tests & physical sanity checks
uv run python scripts/run_module1.py  # Recompute Module 1 JSON/CSV, figures, and interactive HTML
```

---

## Repository Conventions

See [AGENTS.md](AGENTS.md) for privacy rules, directory conventions, and research standards.

## License

[MIT](LICENSE)
