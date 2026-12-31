# ourfuture

**First-principles modeling and simulation of post-singularity economic, physical, and game-theoretic futures.**

This open research project explores how artificial superintelligence (ASI), robotics, and energy breakthroughs could reshape prices, wages, capital concentration, demographics, social contracts, and international power over the next **20–30 years** (transition + early post-singularity) and beyond (**50–100+ years**).

Every modeling assumption and structural choice is tracked openly—with explicit `Human` / `Agent` / `Joint` attribution—in [docs/decisions-and-assumptions.md](docs/decisions-and-assumptions.md).

---

## Research Roadmap

| Module | Topic | Status | Key Output |
|---|---|---|---|
| **Module 1** | **Physical Cost Floors ("Speed of Light" Ceilings)** — Energy & 24/7 BESS firming, TW_e waste heat & PV albedo, compute, robotics cohort buildout & minerals, food photosynthesis vs. DAC fermentation, freshwater SWRO, shelter vs. positional land | **Complete (v1.1)** | [Module 1 Report](docs/module1-physical-floors.md), [summary.json](results/module1/summary.json) |
| **Module 2** | **Macroeconomic Production, Prices & Capital Concentration** — Nested CES production, Singleton vs. Oligopoly vs. Commoditized AI, deflation of necessities vs. inflation of positional goods, "chess economy" | *Planned* | — |
| **Module 3** | **Transition Dynamics & Demographics** — 5–15 yr cognitive-vs-physical automation gap, capital buildout shocks, fertility & radical longevity | *Planned* | — |
| **Module 4** | **Game Theory, Social Contracts & Geopolitics** — UBI vs. Universal Basic Equity vs. patronage equilibria; Frontier vs. Resource-Rich vs. Labor-Abundant nations | *Planned* | — |

See [docs/plans/2026-12-30-roadmap-and-module1.md](docs/plans/2026-12-30-roadmap-and-module1.md) for the full design plan.

---

## Snapshot of Module 1 Findings (v1.1)

| Scenario | Firm Energy | Cognitive Labor (50k tok/hr) | Physical Robot Labor | Food Supply | Coastal Water | Per-Person Basic Basket* |
|---|---:|---:|---:|---:|---:|---:|
| **Baseline (2026)** | $0.078/kWh | $0.085/hr | $19.08/hr | $1.80/day | $0.77/m³ | $707/mo |
| **Constrained Transition** | $0.056/kWh | $0.0037/hr | $2.79/hr | $1.40/day | $0.67/m³ | $419/mo |
| **Abundant Solar (No Fusion)** | $0.040/kWh | $0.00030/hr | $0.68/hr | $1.05/day | $0.33/m³ | $228/mo |
| **Fusion / Post-Scarcity** | $0.016/kWh | $0.000016/hr | $0.18/hr | $0.76/day | $0.24/m³ | $152/mo |

> <sup>*</sup>*Per-Person Basic Material Basket = 30.42 days of 3,000 kcal/day food + 40 m² share of a 100 m² abundant-land home (2.5-person household, non-depreciating land carry) + 300 kWh/mo electricity + 6.1 m³/mo municipal desalinated water (2026 USD). In `Abundant Solar`, flexible industrial loads (SWRO water, optional fermentation backstop) use co-located solar ($0.022/kWh) while staple food stays on automated open-field agriculture ($1.05/day). The 2040s no-fusion sensitivity band spans **$157–$503/person/mo**, while prime urban housing remains 77%–95% positional land.*

![Cognitive and Physical Labor Cost Floors](docs/figures/fig2_labor_cost_floors.png)

Read the full analysis and all five figures in [docs/module1-physical-floors.md](docs/module1-physical-floors.md).

---

## Quickstart

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/):

```bash
uv sync                                 # Install dependencies
uv run pytest                           # Run unit tests & physical sanity checks
uv run python scripts/run_module1.py    # Recompute Module 1 JSON/CSV, figures, and interactive HTML
uv run python scripts/check_markdown.py # Verify links & live GitHub GFM rendering
```

---

## Repository Conventions

See [AGENTS.md](AGENTS.md) for privacy rules, independent review standards, directory conventions, and research guidelines.

## License

[MIT](LICENSE)
