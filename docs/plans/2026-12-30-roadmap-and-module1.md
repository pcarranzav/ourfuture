# Research Roadmap & Module 1 Plan

- **Date:** 2026-12-30 (updated 2026-12-31 for global benchmarks & glossary)
- **Scope:** Near-to-medium term (next 20–30 years) baseline with clear hooks to long-term (50–100+ years) physical ceilings, covering both Organisation for Economic Co-operation and Development (OECD) and Developing economies. Aligned/controllable Artificial Superintelligence (ASI) baseline (`D-001`, `D-002`, `D-007`). See [glossary.md](../glossary.md) for full term definitions.

---

## Overall 4-Module Architecture

1. **Module 1 — Physical Cost Floors ("Speed of Light" Ceilings)** *(Complete v1.2)*
   - Bottom-up physics and engineering unit economics for:
     - Energy (co-located & 24/7 firm Solar + Battery Energy Storage System (BESS), Fission, Fusion), Terawatts Electric (TW_e) waste-heat ceiling, and desert Photovoltaic (PV) albedo warming
     - Compute & cognitive labor (Landauer limit vs. practical Complementary Metal-Oxide-Semiconductor (CMOS)/photonic floors, USD/hr equivalent across baseline & heavy agentic loops)
     - Robotics & physical labor (Bill of Materials (BOM), amortized USD/hr, continuous cohort buildout lag, virgin vs. recycled mineral budgets, cross-pillar Copper)
     - Food & land (open-field growing-season photosynthesis limit & automated baseline crops vs. solar/fusion + Direct Air Capture (DAC) fermentation backstop and animal-protein/feed disrupter)
     - Freshwater & desalination (Seawater Reverse Osmosis (SWRO) thermodynamic floor vs. inland gravity/pipeline ceiling)
     - Shelter (depreciating structure + utilities across Developing & OECD baselines vs. non-depreciating positional land)
   - Output: Cost-floor distributions with Optimistic / Baseline / Conservative sensitivity bands, global OECD + Developing benchmarks, physical bottleneck scorecard, and scenario parameters feeding directly into Module 2.

2. **Module 2 — Macroeconomic Production, Prices & Capital Concentration** *(Next)*
   - Nested Constant Elasticity of Substitution (CES) production model separating human cognitive labor, human physical labor, Artificial Intelligence (AI) compute, robotic capital, energy/materials, and fixed positional land.
   - Compare market-structure regimes: **Singleton**, **Oligopoly**, and **Commoditized / Multipolar Intelligence**.
   - Quantify: wage share vs. capital/land rent share, deflation of material necessities vs. inflation of positional goods, size of the "human-authenticity / chess economy," and OECD vs. Developing macro asymmetry.

3. **Module 3 — Transition Dynamics & Demographics** *(Planned)*
   - Dynamic time-stepping over 2026–2056+: cognitive automation preceding robotic saturation by 5–15 years, capital accumulation lags, debt/deflation shocks, and demographic/longevity feedbacks.

4. **Module 4 — Game Theory, Social Contracts & Geopolitics** *(Planned)*
   - Domestic political-economy game: bargaining power when labor's outside option vanishes (Universal Basic Income (UBI) vs. Universal Basic Equity (UBE) vs. patronage/neo-feudal equilibria).
   - International trade & geopolitics: Frontier AI Nations vs. Resource-Rich Nations vs. Labor-Abundant Developing Nations under **Open Commodity Diffusion** vs. **Mercantilist Export Controls**.

---

## Module 1 Implementation Plan

### Package Structure (`src/ourfuture/module1/`)

- `energy.py`: Levelized Cost of Electricity (LCOE) model combining Capital Recovery Factor (CRF), Capital Expenditure (CapEx), Capacity Factor (CF), Operations and Maintenance (O&M), fuel, and bottom-up 24/7 BESS firming, plus Terawatts Thermal (TW_th) vs. TW_e planetary waste-heat curves and desert PV albedo warming.
- `compute.py`: Inference cost per 1M tokens and per human-equivalent cognitive work-hour (baseline 50k & 10× agentic 500k tokens/hr) as a function of energy price, hardware/algorithmic J/token efficiency, cluster CapEx/W, utilization, and Power Usage Effectiveness (PUE); comparison against 300 K Landauer bound.
- `robotics.py`: Bottom-up BOM cost model for a ≈60 kg general-purpose humanoid/industrial robot, amortized hourly cost across manufacturing scales, continuous logistic Ordinary Differential Equation (ODE) + exact 5-yr cohort fleet buildout, virgin vs. closed-loop recycled minerals, and cross-pillar Copper budget.
- `food.py`: Open-field temperate growing-season photosynthesis ceiling & automated baseline crops vs. PV/fusion + DAC electro-fermentation backstop; computes people/ha, land & power for 10B humans, and USD/person/day floor.
- `water.py`: SWRO coastal desalination floor vs. inland gravitational lift & pipeline conveyance ceiling (USD/m³, kWh/m³, and monthly municipal per-person cost).
- `shelter.py`: Decomposes housing cost into depreciating structure + site utilities vs. non-depreciating positional land carry across Developing Rural, OECD Rural, OECD Suburban, and Global Prime Urban archetypes.
- `scenarios.py`: Integrates all six pillars across four coherent regimes (`Baseline_2026`, `Constrained_Transition`, `Abundant_Solar_No_Fusion`, `Fusion_Post_Scarcity`), a `Developing_World_2026_Subsistence` reference, and Optimistic / Baseline / Conservative sensitivity bands.
- `plots.py`: Generates five static charts (`docs/figures/`) and an interactive Plotly HTML explorer (`results/module1/module1_explorer.html`).

### Verification & Outputs

- `tests/test_module1.py`: Unit tests validating validation guards, exact additive/conservation identities, logistic ODE stability for fast doubling, cohort retirement, non-depreciating land carry, SWRO thermodynamic bounds, developing-world benchmark sanity, sensitivity ordering, and plot generation.
- `scripts/run_module1.py`: End-to-end deterministic runner generating `results/module1/summary.json`, `results/module1/scenario_table.csv`, interactive HTML, and PNG figures.
- `scripts/check_markdown.py`: Static + live GitHub Flavored Markdown (GFM) renderer checker verifying links, math blocks, and zero accidental strikethrough.
- `docs/module1-physical-floors.md` & `docs/glossary.md`: Evergreen narrative report and plain-language glossary feeding into Module 2.
