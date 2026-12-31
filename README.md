# ourfuture

**First-principles modeling and simulation of post-singularity economic, physical, and game-theoretic futures.**

This open research project explores how Artificial Superintelligence (ASI), robotics, and energy breakthroughs could reshape prices, wages, capital concentration, demographics, social contracts, and international power across both developed (Organisation for Economic Co-operation and Development (OECD)) and developing economies over the next **20–30 years** (transition + early post-singularity) and beyond (**50–100+ years**).

- **Interactive Research Website (Living Atlas):** Explore the visual story, animated economy flows, and interactive simulators (global OECD & Developing material baskets, waste-heat ceiling, robot fleet buildout, substitutability $\sigma$, Chess Economy, live Lorenz curve & redistribution sandbox) in [`site/index.html`](site/index.html) (auto-deployed to [pcarranzav.github.io/ourfuture](https://pcarranzav.github.io/ourfuture/) via GitHub Pages).
- **Decisions & Assumptions Log:** Every modeling assumption and structural choice is tracked openly—with explicit `Human` / `Agent` / `Joint` attribution—in [docs/decisions-and-assumptions.md](docs/decisions-and-assumptions.md).
- **Glossary:** Plain-language definitions of all acronyms and physics/economics terms live in [docs/glossary.md](docs/glossary.md).

---

## Research Roadmap

| Module | Topic | Status | Key Output |
|---|---|---|---|
| **Module 1** | **Physical Cost Floors ("Speed of Light" Ceilings)** — Energy & 24/7 Battery Energy Storage System (BESS) firming, Terawatts Electric (TW_e) waste heat & Photovoltaic (PV) albedo, compute, robotics cohort buildout & minerals, food photosynthesis vs. Direct Air Capture (DAC) fermentation, coastal Seawater Reverse Osmosis (SWRO) freshwater, shelter (OECD & Developing) vs. positional land | **Complete (v1.2)** | [Module 1 Report](docs/module1-physical-floors.md), [summary.json](results/module1/summary.json) |
| **Module 2** | **Macroeconomic Production, Prices & Capital Concentration** — Nested Constant Elasticity of Substitution (CES) production (near-perfect ASI substitutability baseline + $\sigma = \infty$ limit), Application Programming Interface (API)-Markup vs. Vertical Buyout across Singleton / Oligopoly / Commoditized Artificial Intelligence (AI), deflation of necessities vs. inflation of positional goods, "chess economy", OECD vs. Developing macro asymmetry | **Complete (v1.2)** | [Module 2 Report](docs/module2-macro-distribution.md), [summary.json](results/module2/summary.json) |
| **Module 3** | **Transition Dynamics & Demographics** — 5–15 yr cognitive-vs-physical automation gap, capital buildout shocks, fertility & radical longevity | *Planned* | — |
| **Module 4** | **Game Theory, Social Contracts & Geopolitics** — Universal Basic Income (UBI) vs. Universal Basic Equity (UBE) vs. patronage equilibria; Frontier vs. Resource-Rich vs. Labor-Abundant nations | *Planned* | — |

See [docs/plans/2026-12-30-roadmap-and-module1.md](docs/plans/2026-12-30-roadmap-and-module1.md) for the overall roadmap and Module 1 design.

---

## Snapshot of Module 1 Findings (v1.2)

| Scenario | Firm Energy | Cognitive Labor (50k tok/hr) | Physical Robot Labor | Food Supply | Coastal Water | OECD-Standard Basket* |
|---|---:|---:|---:|---:|---:|---:|
| **2026 OECD Baseline** | $0.078/kWh | $0.085/hr | $19.08/hr | $1.80/day | $0.77/m³ | $707/mo |
| **Constrained Transition** | $0.056/kWh | $0.0037/hr | $2.79/hr | $1.40/day | $0.67/m³ | $419/mo |
| **Abundant Solar (No Fusion)** | $0.040/kWh | $0.00030/hr | $0.68/hr | $1.05/day | $0.33/m³ | $228/mo |
| **Fusion / Post-Scarcity** | $0.016/kWh | $0.000016/hr | $0.18/hr | $0.76/day | $0.24/m³ | $152/mo |

> <sup>*</sup>*OECD-Standard Material Basket = 30.42 days of 3,000 kcal/day food + 40 m² share of a 100 m² modern abundant-land home (2.5-person household, non-depreciating land carry) + 300 kWh/mo electricity + 6.1 m³/mo municipal desalinated water (2026 USD). For global context, our **2026 Developing-World Subsistence Benchmark** (20 m²/person local-labor dwelling, $1.30/day local staples, 80 kWh/mo power, 100 L/day water) is **$153/person/mo** today—meaning post-abundance brings a full OECD-quality material life down toward today's developing-world subsistence price floor (2040s no-fusion sensitivity band **$157–$503/person/mo**), while prime urban housing remains 77%–95% positional land.*

![Cognitive and Physical Labor Cost Floors](docs/figures/fig2_labor_cost_floors.png)

Read the full analysis and all five figures in [docs/module1-physical-floors.md](docs/module1-physical-floors.md).

---

## Snapshot of Module 2 Findings (v1.2 — Near-Perfect ASI Baseline, $\sigma_c = 5.0, \sigma_p = 3.5$)

| Metric (`Abundant Solar`; market regime noted) | OECD (Developed) | Developing (Global South) |
|---|---:|---:|
| **Real Material Output ($Y_M$, Commoditized AI)** | 6.78× 2026 (7.98× at $\sigma = \infty$) | 3.19× 2026 (5.65× at $\sigma = \infty$) |
| **Material-Sector Human Labor Share (Commoditized AI)** | 65.3% → 2.2% (0.35% at $\sigma = \infty$) | 64.5% → 15.0% (1.45% at $\sigma = \infty$) |
| **Positional Price Inflation ($`P_P / P_M`$, Oligopoly)** | 7.06× (10.11× Fusion) | 3.05× (6.42× Fusion) |
| **Pre-Tax Income Gini (Laissez-Faire → UBE, Oligopoly)** | 0.68 → 0.41 (0.77 Buyout Singleton) | 0.72 → 0.46 (0.80 Buyout Singleton) |
| **Bottom 50% Material Welfare (Laissez-Faire → UBE, Oligopoly)** | 5.43× → 20.43× OECD baskets | 1.55× → 5.34× Local (1.16× OECD) |

![Inequality and Redistribution Regimes](docs/figures/fig9_inequality_and_redistribution.png)

Read the full analysis and all four figures in [docs/module2-macro-distribution.md](docs/module2-macro-distribution.md).

---

## Quickstart

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/):

```bash
uv sync                                 # Install dependencies
uv run pytest                           # Run unit tests & physical/economic sanity checks
uv run python scripts/run_module1.py    # Recompute Module 1 JSON/CSV, figures, and interactive HTML
uv run python scripts/run_module2.py    # Recompute Module 2 JSON/CSV, figures, and interactive HTML
uv run python scripts/build_site.py     # Rebuild Living Research Atlas site data from models & docs
uv run python scripts/check_markdown.py # Verify links & live GitHub Flavored Markdown (GFM) rendering
```

To preview the interactive website locally, open `site/index.html` directly in a browser (offline-ready) or serve it with `python3 -m http.server 8000 -d site`.

---

## Repository Conventions

See [AGENTS.md](AGENTS.md) for privacy rules, global-scope & acronym standards, independent review gates, and directory conventions.

## License

[MIT](LICENSE)
