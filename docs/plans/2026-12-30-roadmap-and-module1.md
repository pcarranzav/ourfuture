# Research Roadmap & Module 1 Plan

- **Date:** 2026-12-30
- **Scope:** Near-to-medium term (next 20–30 years) baseline with clear hooks to long-term (50–100+ years) physical ceilings. Aligned/controllable ASI baseline (`D-001`, `D-002`).

---

## Overall 4-Module Architecture

1. **Module 1 — Physical Cost Floors ("Speed of Light" Ceilings)** *(Complete v1.1)*
   - Bottom-up physics and engineering unit economics for:
     - Energy (co-located & 24/7 firm Solar+BESS, Fission, Fusion), TW_e waste-heat ceiling, and desert PV albedo warming
     - Compute & cognitive labor (Landauer vs. practical CMOS/photonic floors, USD/hr equivalent across baseline & heavy agentic loops)
     - Robotics & physical labor (BOM, amortized USD/hr, continuous cohort buildout lag, virgin vs. recycled mineral budgets, cross-pillar Copper)
     - Food & land (open-field growing-season photosynthesis limit vs. solar/fusion + DAC electro-fermentation paradigm shift)
     - Freshwater & desalination (SWRO thermodynamic floor vs. inland gravity/pipeline ceiling)
     - Shelter (depreciating structure + utilities vs. non-depreciating positional land)
   - Output: Cost-floor distributions with Low/Baseline/Conservative sensitivity bands, physical bottleneck scorecard, and scenario parameters feeding directly into Module 2.

2. **Module 2 — Macroeconomic Production, Prices & Capital Concentration** *(Next)*
   - Nested CES production model separating human cognitive labor, human physical labor, AI compute, robotic capital, energy/materials, and fixed positional land.
   - Compare market-structure regimes: **Singleton**, **Oligopoly**, and **Commoditized / Multipolar Intelligence**.
   - Quantify: wage share vs. capital/land rent share, deflation of material necessities vs. inflation of positional goods, and the size of the "human-authenticity / chess economy."

3. **Module 3 — Transition Dynamics & Demographics** *(Planned)*
   - Dynamic time-stepping over 2026–2056+: cognitive automation preceding robotic saturation by 5–15 years, capital accumulation lags, debt/deflation shocks, and demographic/longevity feedbacks.

4. **Module 4 — Game Theory, Social Contracts & Geopolitics** *(Planned)*
   - Domestic political-economy game: bargaining power when labor's outside option vanishes (UBI vs. Universal Basic Equity vs. patronage/neo-feudal equilibria).
   - International trade & geopolitics: Frontier AI Nations vs. Resource-Rich Nations vs. Labor-Abundant Developing Nations under **Open Commodity Diffusion** vs. **Mercantilist Export Controls**.

---

## Module 1 Implementation Plan

### Package Structure (`src/ourfuture/module1/`)

- `energy.py`: LCOE model (`CRF(r, N) * CapEx / (CF * 8760) + O&M + Fuel + Firming/Grid`), bottom-up 24/7 BESS firming, TW_th vs. TW_e planetary waste-heat curves, and desert PV albedo warming.
- `compute.py`: Inference cost per 1M tokens and per human-equivalent cognitive work-hour (baseline 50k & 10× agentic 500k tokens/hr) as a function of energy price, hardware/algorithmic J/token efficiency, cluster CapEx/W, utilization, and PUE; comparison against 300 K Landauer bound.
- `robotics.py`: Bottom-up BOM cost model for a ≈60 kg general-purpose humanoid/industrial robot, amortized hourly cost across manufacturing scales, continuous logistic ODE + exact 5-yr cohort fleet buildout, virgin vs. closed-loop recycled minerals, and cross-pillar Copper budget.
- `food.py`: Open-field temperate growing-season photosynthesis ceiling (insolation × active canopy fraction × photosynthetic efficiency × harvest index) vs. PV/fusion + DAC electro-fermentation; computes people/ha, land & power for 10B humans, and USD/person/day floor.
- `water.py`: SWRO coastal desalination floor vs. inland gravitational lift & pipeline conveyance ceiling (USD/m³, kWh/m³, and monthly municipal per-person cost).
- `shelter.py`: Decomposes housing cost into depreciating structure + site utilities vs. non-depreciating positional land carry across urban/suburban/rural archetypes.
- `scenarios.py`: Integrates all six pillars across four coherent regimes (`Baseline_2026`, `Constrained_Transition`, `Abundant_Solar_No_Fusion`, `Fusion_Post_Scarcity`) plus Optimistic / Baseline / Conservative sensitivity bands.
- `plots.py`: Generates five static charts (`docs/figures/`) and an interactive Plotly HTML explorer (`results/module1/module1_explorer.html`).

### Verification & Outputs

- `tests/test_module1.py`: Unit tests validating validation guards, exact additive/conservation identities, logistic ODE stability for fast doubling, cohort retirement, non-depreciating land carry, SWRO thermodynamic bounds, sensitivity ordering, and plot generation.
- `scripts/run_module1.py`: End-to-end deterministic runner generating `results/module1/summary.json`, `results/module1/scenario_table.csv`, interactive HTML, and PNG figures.
- `scripts/check_markdown.py`: Static + live GitHub GFM renderer checker verifying links, math blocks, and zero accidental strikethrough.
- `docs/module1-physical-floors.md`: Evergreen narrative report explaining equations, results, physical "speed of light" takeaways, and open questions feeding into Module 2.
