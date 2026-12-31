# ourfuture

**First-principles modeling and simulation of post-singularity economic, physical, demographic, and game-theoretic futures.**

*A collaboration between Pablo Carranza Velez and Gemini Neon.*

This open research project explores how Artificial Superintelligence (ASI), robotics, and energy breakthroughs could reshape prices, wages, capital concentration, demographics, social contracts, and international power across both developed (Organisation for Economic Co-operation and Development (OECD)) and developing economies over the next **20–30 years** (transition + early post-singularity) and beyond (**50–100+ years**).

> **Scope & Boundaries:** This baseline models an **Earth-only economy** with broadly controllable ASI and non-nuclear interstate competition so we can isolate physical, macroeconomic, demographic, and institutional game-theoretic dynamics. Alignment failure (`p(doom)`) and kinetic superpower war are real exogenous tail risks outside the baseline—and on the upside, a likely future **space economy** (orbital solar/compute, off-world minerals, and habitats) would relax Earth's thermal, mineral, and eventually land limits.

- **Interactive Research Website (Living Atlas):** Explore all four live modules—animated economy flows, global OECD & Developing material baskets, waste-heat gauge, robot cohort buildout, substitutability $\sigma = \infty$, live Lorenz curve & redistribution sandbox, two-wave transition curves, Fisher mortgage debt-deflation, 2101 Leslie demographics, interactive 2D social-contract phase diagram, state-capture tipping cliff, and 3-bloc geopolitics—in [`site/index.html`](site/index.html) (auto-deployed to [pcarranzav.github.io/ourfuture](https://pcarranzav.github.io/ourfuture/) via GitHub Pages).
- **Synthesis & Epilogue:** Six 10-year levers for the 2026–2036 window and reflections on human purpose beyond raw numbers in [docs/synthesis-and-epilogue.md](docs/synthesis-and-epilogue.md).
- **Decisions & Assumptions Log:** Every modeling assumption and structural choice is tracked openly—with explicit `Human` / `Agent` / `Joint` attribution—in [docs/decisions-and-assumptions.md](docs/decisions-and-assumptions.md).
- **Glossary:** Plain-language definitions of all acronyms and physics/economics/game-theory terms live in [docs/glossary.md](docs/glossary.md).

---

## Research Roadmap

| Module | Topic | Status | Key Output |
|---|---|---|---|
| **Module 1** | **Physical Cost Floors ("Speed of Light" Ceilings)** — Energy & 24/7 Battery Energy Storage System (BESS) firming, Terawatts Electric (TW_e) waste heat & Photovoltaic (PV) albedo, compute, robotics cohort buildout & minerals, food photosynthesis vs. Direct Air Capture (DAC) fermentation, coastal Seawater Reverse Osmosis (SWRO) freshwater, shelter (OECD & Developing) vs. positional land | **Complete (v1.2)** | [Module 1 Report](docs/module1-physical-floors.md), [summary.json](results/module1/summary.json) |
| **Module 2** | **Macroeconomic Production, Prices & Capital Concentration** — Nested Constant Elasticity of Substitution (CES) production (near-perfect ASI substitutability baseline + $\sigma = \infty$ limit), Application Programming Interface (API)-Markup vs. Vertical Buyout across Singleton / Oligopoly / Commoditized Artificial Intelligence (AI), deflation of necessities vs. inflation of positional goods, "chess economy", OECD vs. Developing macro asymmetry | **Complete (v1.2)** | [Module 2 Report](docs/module2-macro-distribution.md), [summary.json](results/module2/summary.json) |
| **Module 3** | **Transition Dynamics & Demographics (2026–2101)** — 10–21 yr cognitive-vs.-physical unemployment waves, payroll-tax fiscal scissors vs. capital-tax modernization, Fisher mortgage debt-deflation across Consumer Price Index (CPI) / Nominal Gross Domestic Product (NGDP) / Fixed Money, exact 21-cohort Leslie global demographics to 2101 | **Complete (v1.0)** | [Module 3 Report](docs/module3-transition-demographics.md), [summary.json](results/module3/summary.json) |
| **Module 4** | **Game Theory, Social Contracts & Geopolitics** — Two-period Selectorate bargaining Subgame-Perfect Equilibrium (SPE) phase diagrams (Universal Basic Equity (UBE) vs. Universal Basic Income (UBI) vs. Bread-and-Circuses vs. Coercion), Frontier AI Lab vs. Host State capture under race pressure, 3-bloc global diffusion & 2-superpower export-control game | **Complete (v1.0)** | [Module 4 Report](docs/module4-game-theory-geopolitics.md), [summary.json](results/module4/summary.json) |

---

## Snapshot of Module 1 Findings (v1.2)

| Scenario | Firm Energy | Cognitive Labor (50k tok/hr) | Physical Robot Labor | Food Supply | Coastal Water | OECD-Standard Basket* |
|---|---:|---:|---:|---:|---:|---:|
| **2026 OECD Baseline** | $0.078/kWh | $0.085/hr | $19.08/hr | $1.80/day | $0.77/m³ | $707/mo |
| **Constrained Transition** | $0.056/kWh | $0.0037/hr | $2.79/hr | $1.40/day | $0.67/m³ | $419/mo |
| **Abundant Solar (No Fusion)** | $0.040/kWh | $0.00030/hr | $0.68/hr | $1.05/day | $0.33/m³ | $228/mo |
| **Fusion / Post-Scarcity** | $0.016/kWh | $0.000016/hr | $0.18/hr | $0.76/day | $0.24/m³ | $152/mo |

> <sup>*</sup>*Core 4-Commodity Physical Input Floor (OECD-Standard) = 30.42 days of 3,000 kcal/day food + 40 m² share of a 100 m² modern abundant-land home (2.5-person household, non-depreciating land carry) + 300 kWh/mo wholesale firm electricity + 6.1 m³/mo coastal desalinated water (constant 2026 USD; excludes healthcare, transport, retail distribution tariffs, consumer durables, and taxes). Our **2026 Developing-World Local Subsistence Floor** is **$153/person/mo** today (falling to **$94/mo** under Abundant Solar and **$70/mo** under Fusion), while prime urban housing remains 77%–95% positional land.*

![Cognitive and Physical Labor Cost Floors](docs/figures/fig2_labor_cost_floors.png)

Read the full analysis in [docs/module1-physical-floors.md](docs/module1-physical-floors.md).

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

Read the full analysis in [docs/module2-macro-distribution.md](docs/module2-macro-distribution.md).

---

## Snapshot of Module 3 Findings (v1.0 — Transition Dynamics & 2101 Demographics)

| Dimension (`Baseline_Messy_Middle` / 2101 Attractors) | OECD (Developed) | Developing / Global |
|---|---:|---:|
| **Two-Wave Frictional Unemployment** | Cog **20.8%** (2031) → Phys **33.4%** (2046); Peak **38.1%** (+15y gap) | Cog **6.2%** (2033) → Phys **16.0%** (2053); Peak **22.5%** (+20y gap) |
| **Permanent Post-Work (Capped Chess, 2056)** | **67.0%** non-employed (8.0% Material + 25.0% Chess cap) | **14.7%** Baseline / **51.2%** Fast Robots |
| **Fiscal Scissors (Legacy Deficit → Capital-Tax Reform)** | **−4.77% Gross Domestic Product (GDP)** (2031) → **+9.71% GDP** (2045) | **−2.09% GDP** (2052) → **+7.79% GDP** (2045) |
| **Fisher Mortgage Peak Loan-to-Value (LTV) (`Fixed Money` vs. `CPI +2%`)** | **562.2%** stress bound (25 underwater yrs) vs. **80.0%** (0 yrs); Prime Urban **26.9×** | **87.5%** (0 underwater yrs) vs. **80.0%** (0 yrs); Prime Urban **7.7×** |
| **2101 Global Population (21-Cohort Leslie, from 8.20B)** | Anti-Natalist **7.75B** • Cultural Selection **9.09B** | Longevity Escape Velocity (LEV) **10.76B** (med. age **59.4**) • Pro-Natalist **13.22B** |

![Two-Wave Messy Middle Unemployment](docs/figures/fig10_messy_middle_unemployment.png)

Read the full analysis in [docs/module3-transition-demographics.md](docs/module3-transition-demographics.md).

---

## Snapshot of Module 4 Findings (v1.0 — Game Theory, Social Contracts & Geopolitics)

| Strategic Pillar | Key Equilibrium Result |
|---|---|
| **Domestic Social Contract (SPE)** | Pre-Committed Constitutional UBE (`28%–30%` GDP = **16.0×** OECD material / **7.6×** Stone-Geary composite, **4.6×** Dev local baskets) requires lock-in at $`\kappa \ge 0.28\text{–}0.30`$; below that, **Bread-and-Circuses Patronage** (`6.5%–7.5%` GDP) strictly beats violent coercion across realistic all-in coercion & coup-proofing costs ($`c_{\text{sec}} \ge 5.5\%\text{–}7.0\%`$). |
| **Frontier Lab vs. Host State** | Under baseline regulation, international race pressure $\rho_{\text{race}} \ge 0.59$ tips the Nash equilibrium into a **State-Fused National Champion Singleton**; **Velocity-Preserving Sovereign Equity** keeps Cooperative UBE State-dominant across $\rho_{\text{race}} \in [0, 1]$. |
| **3-Bloc Global Diffusion (≈2045)** | Labor-Abundant Developing (`4.5B` people) reaches **2.72×** local subsistence under **Open Diffusion** and **1.85×** under **Bipolar Tech-Bloc Competition** (the unique 2-Superpower Nash Equilibrium), vs. collapsing to **0.27×** under a **Mercantilist Cartel** (`139.8×` global gap). |

![Domestic Social-Contract SPE Phase Diagram](docs/figures/fig14_domestic_phase_diagram.png)

Read the full analysis in [docs/module4-game-theory-geopolitics.md](docs/module4-game-theory-geopolitics.md).

---

## Quickstart

Requires Python 3.11+ and [`uv`](https://docs.astral.sh/uv/):

```bash
uv sync                                 # Install dependencies
uv run pytest                           # Run unit tests & physical/economic/game-theoretic checks
uv run python scripts/run_module1.py    # Recompute Module 1 JSON/CSV, figures, and interactive HTML
uv run python scripts/run_module2.py    # Recompute Module 2 JSON/CSV, figures, and interactive HTML
uv run python scripts/run_module3.py    # Recompute Module 3 JSON/CSV, figures, and interactive HTML
uv run python scripts/run_module4.py    # Recompute Module 4 JSON/CSV, figures, and interactive HTML
uv run python scripts/build_site.py     # Rebuild Living Research Atlas site data from models & docs
uv run python scripts/check_markdown.py # Verify links & live GitHub Flavored Markdown (GFM) rendering
```

To preview the interactive website locally, open `site/index.html` directly in a browser (offline-ready) or serve it with `python3 -m http.server 8000 -d site`.

---

## Repository Conventions

See [AGENTS.md](AGENTS.md) for privacy rules, global-scope & acronym standards, independent review gates, and directory conventions.

## License

[MIT](LICENSE)
