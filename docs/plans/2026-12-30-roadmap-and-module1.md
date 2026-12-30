# Research Roadmap & Module 1 Plan

**Date:** 2026-12-30  
**Scope:** Near-to-medium term (next 20–30 years) baseline with clear hooks to long-term (50–100+ years) physical ceilings. Aligned/controllable ASI baseline (`D-001`, `D-002`).

---

## Overall 4-Module Architecture

1. **Module 1 — Physical Cost Floors ("Speed of Light" Ceilings)** *(Current)*
   - Bottom-up physics and engineering unit economics for:
     - Energy (Solar+BESS, Fission, Fusion) & planetary waste heat
     - Compute & cognitive labor (Landauer vs. practical CMOS/photonic floors, \$/hr equivalent)
     - Robotics & physical labor (BOM, amortized \$/hr, fleet buildout lag & mineral bottlenecks)
     - Food & land (open-field photosynthesis limit vs. solar-to-fermentation paradigm shift)
     - Shelter (reproducible structure vs. irreducible positional land)
   - Output: Clean cost-floor distributions, physical bottleneck scorecard, and scenario parameters that feed directly into Module 2.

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
- `energy.py`: LCOE model (`CRF(r, N) * CapEx / (CF * 8760) + O&M + Fuel + Firming/Grid`), sensitivity sweeps across CapEx and WACC, plus planetary waste-heat warming curve.
- `compute.py`: Inference cost per 1M tokens and per human-equivalent cognitive work-hour as a function of energy price, J/token efficiency, chip CapEx/W, utilization, and PUE; comparison against Landauer bound and human knowledge-worker wages.
- `robotics.py`: Bottom-up BOM cost model for a ~60 kg general-purpose humanoid/industrial robot, amortized hourly cost across manufacturing scales (early prototype → mass automotive scale → robotic self-manufacturing), plus a logistic/exponential fleet buildout & critical-mineral demand model (copper, lithium, NdFeB rare earths).
- `food.py`: Open-field solar-to-calorie model (insolation × PAR × photosynthetic efficiency × harvest index) vs. PV + electro-fermentation / synthetic calorie production; calculates maximum people fed per hectare, land footprint for 8B–10B humans, and \$/person/day floor.
- `shelter.py`: Decomposes housing cost into reproducible structure (materials + automated construction labor) vs. non-reproducible land/location premium across urban/suburban/rural archetypes.
- `scenarios.py`: Integrates all five pillars across four coherent regimes (`2026 Baseline`, `Abundant Solar / No Fusion`, `Mature Fusion / Post-Scarcity`, `Resource/Permitting Constrained`).
- `plots.py`: Generates clean static charts (`docs/figures/`) and an interactive Plotly HTML explorer (`results/module1/module1_explorer.html`).

### Verification & Outputs
- `tests/test_module1.py`: Unit tests validating physical constants, monotonic sensitivity (e.g., lower electricity cost lowers compute/food/robot costs), Landauer lower bound compliance, energy conservation, and scenario ordering.
- `scripts/run_module1.py`: End-to-end deterministic runner generating `results/module1/summary.json`, `results/module1/scenario_table.csv`, interactive HTML, and PNG figures.
- `docs/module1-physical-floors.md`: Evergreen narrative report explaining the equations, results, physical "speed of light" takeaways, and open questions feeding into Module 2.
