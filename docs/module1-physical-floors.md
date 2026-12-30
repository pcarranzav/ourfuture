# Module 1: Physical Cost Floors ("Speed of Light" Ceilings)

> **Purpose:** Before modeling wages, inequality, UBI, or geopolitics (Modules 2–4), we establish from first principles what *physics and engineering* allow to become abundant—and what stays stubbornly scarce even with aligned superintelligence.
>
> All parameters and assumptions are logged in [decisions-and-assumptions.md](decisions-and-assumptions.md) (`A-001`–`A-012`), and all numbers are reproduced deterministically via `uv run python scripts/run_module1.py`.

---

## Executive Summary

| Physical Pillar | 2026 Baseline | Abundant Solar (No Fusion) | Fusion / Post-Scarcity | What Remains Scarce? |
|---|---:|---:|---:|---|
| **Firm Electricity** | \$0.078/kWh (55 W/m²) | \$0.023/kWh (19 W/m²) | \$0.014/kWh (1,800 W/m²) | CapEx, cooling, grid, Earth waste-heat budget |
| **Cognitive Labor** (1 human-hr equiv.) | \$0.11/hr | \$0.00028/hr | \$0.00001/hr | Frontier R&D compute (Jevons absorption), energy |
| **Physical Labor** (1 human-hr equiv.) | \$19.40/hr | \$0.68/hr | \$0.17/hr | Buildout lag (5–15 yrs), NdPr rare earths & Li (substitutable) |
| **Food Supply** (3,000 kcal/day) | \$1.80/day (40 ppl/ha) | \$1.08/day (722 ppl/ha) | \$0.57/day (5,775 ppl/ha) | Artisanal/traditional open-field crops & land |
| **Shelter — Rural / Abundant Land** | \$1,190/mo (12% land) | \$427/mo (33% land) | \$341/mo (36% land) | Raw materials floor (~25–30 MWh embodied) |
| **Shelter — Prime Urban Core** | \$6,566/mo (78% land) | \$5,284/mo (93% land) | \$5,162/mo (95% land) | **Irreducible positional land** (zero elasticity) |
| **Basic Material Basket** *(food + rural shelter + 500 kWh/mo)* | **\$1,283/mo** | **\$471/mo** | **\$366/mo** | Location, status, and authentic human attention |

**Three headline insights for Module 2 (Macroeconomics):**
1. **Material subsistence can deflate ~65–75% without fusion**, driven by mature solar+BESS, mass-scale robotics, electro-fermentation, and robotic construction on abundant land.
2. **Cognitive and physical automation decouple in time by 5–15 years.** Cognitive labor is *already* 100×–500× cheaper than human wages at marginal cost, whereas scaling general-purpose robots to 1 billion units hits physical factory-doubling and mineral-substitution lags.
3. **Abundance does not eliminate scarcity—it concentrates it.** As reproducible goods (tokens, calories, manufactured structures) deflate toward material/CapEx floors, **positional goods** (prime urban/coastal land, status, exclusive human attention) absorb an overwhelming share of total expenditure.

---

## 1. Energy Cost Floors & Earth's Waste-Heat Ceiling

![Energy LCOE and Planetary Waste Heat](figures/fig1_energy_lcoe_and_waste_heat.png)

### Key Mechanics (`energy.py`, `A-001`–`A-003`)
Electricity cost is modeled bottom-up using the standard Capital Recovery Factor $\text{CRF}(r, N) = \frac{r(1+r)^N}{(1+r)^N - 1}$:

$$\text{LCOE} = \frac{\text{CapEx} \cdot \text{CRF}(r, N) + \text{FOM}}{\text{CF} \cdot 8760} + \text{VOM} + \text{Fuel} + \text{Firming \& Grid}$$

- **Why fusion is not literally "free energy":** Even when fuel cost drops to ~\$0.0003/kWh, a conventional-CapEx fusion plant (\$2,500/kW, 85% CF) still lands around **\$35/MWh (\$0.035/kWh)**—*more expensive* than sunbelt Solar+BESS (**\$23/MWh**) once robotic installation pushes solar CapEx to \$300/kW. Only an ASI-enabled breakthrough compact fusion plant (\$900/kW) undercuts solar on pure price (**\$14/MWh**).
- **Fusion's true superpower is energy density, not price:** Compact fusion delivers **~1,800 W/m²** vs. **~19 W/m²** for sunbelt solar PV (~100× less land)—decisive for dense urban heat, shipping, heavy industry, extreme compute clusters, and off-world expansion.
- **Earth's thermodynamic "speed of light" (waste heat):** Every watt of *non-solar* energy (fossil, fission, fusion) ultimately degrades into heat added directly to Earth's climate system:
  $$\Delta T_{\text{waste}} \approx \lambda \cdot \frac{P_{\text{thermal}}}{A_{\text{Earth}}}, \qquad \lambda \approx 0.81\ \text{K}/(\text{W/m}^2)$$
  - Today's ~19.5 TW global primary power adds only ~0.03°C of direct waste heat.
  - Reaching **+1.0°C of warming from waste heat alone** occurs at **~630 TW** (~32× current civilization power); **+2.0°C** occurs at **~1,259 TW**.
  - *Crucial distinction:* Solar PV largely intercepts sunlight that would have hit Earth anyway (net warming is limited to albedo change), whereas terrestrial fusion/fission hits the planetary thermal wall cleanly—forcing extreme multi-petawatt compute/industry into space over the 50–100+ year horizon (`A-012`).

---

## 2. Cognitive vs. Physical Labor Cost Floors

![Cognitive and Physical Labor Cost Floors](figures/fig2_labor_cost_floors.png)

### Cognitive Labor (`compute.py`, `A-004`–`A-005`)
Modeling inference cost bottom-up from IT energy per token, PUE, electricity price, and amortized cluster CapEx per IT watt (at 50,000 output+reasoning tokens per human-equivalent cognitive hour):
- **2026 Frontier Cluster** (2.0 J/token, \$45/W cluster CapEx, 60% util, \$0.078/kWh): **\$2.20 / 1M tokens** marginal cost (**\$0.11/hr** human-equivalent)—already **~500× cheaper** than a \$55/hr US knowledge worker and **~109× cheaper** than a \$12/hr global median cognitive worker. Notice that **~98% of marginal inference cost today is hardware depreciation, not electricity**!
- **Abundant Solar + Mature Silicon** (0.05 J/token, \$8/W, 80% util, \$0.023/kWh): **\$0.0056 / 1M tokens** (**\$0.00028/hr**)—nearly **200,000× cheaper** than US cognitive labor. Even an agent burning **10 million reasoning tokens/hr** costs only \$0.056/hr.
- **Thermodynamic headroom:** Even our optimistic near-floor photonic/CMOS regime (0.005 J/token) operates at ~$1.7 \times 10^7\times$ above the 300 K **Landauer limit** ($k_B T \ln 2 \approx 2.87 \times 10^{-21}\text{ J/bit}$), leaving enormous theoretical headroom for long-run reversible/cryogenic computing.
- **Two-tier implication:** *Commodity human-equivalent cognition* effectively collapses to zero cost, while *frontier superintelligent search* remains compute-bound due to Jevons Paradox—shifting rents to frontier hardware/energy owners.

### Physical Labor (`robotics.py`, `A-006`)
A ~60 kg general-purpose dexterous robot has a bottom-up **raw material BOM floor of only ~\$1,050** (24 kg structural frame, 6 kg copper, 2 kg NdFeB magnets, 12 kg Li-ion pack, 12 kg gears/bearings, 4 kg sensors/compute).
- **2026 Early Commercial Humanoid** (\$75k CapEx, 0.6× human speed): **\$19.61/human-equiv-hr** — competitive with US factory wages (\$28/hr), *not* developing-world wages (\$5.50/hr).
- **2035 Automotive-Scale Robot** (\$18k CapEx, 1.05× human speed): **\$1.32/human-equiv-hr** — undercuts both developed and median global wages.
- **Robotic Self-Manufacturing Floor** (\$5k CapEx, 1.5× human speed, \$0.014/kWh): **\$0.17/human-equiv-hr** (~165× cheaper than US physical labor; ~32× cheaper than global median physical labor).

---

## 3. The Physical Buildout Lag & Mineral Bottlenecks

![Robotics Buildout and Mineral Bottlenecks](figures/fig3_robotics_buildout_and_minerals.png)

Even once unit economics drop below \$1/hr, **atoms scale far slower than bits** (`A-007`):
- **Factory scaling lag:** Starting from ~50,000 commercial general-purpose humanoids/yr in 2026 and capping at 300M units/yr (~3× global automotive output):
  - At an aggressive **1.0-year doubling time**, the active fleet crosses **1 billion robots** (~65% of global human labor-hours) around **2043**.
  - At a **1.5-year doubling time** (baseline), it reaches 1 billion around **2050** (~62M fleet in 2040).
  - At a **2.5-year constrained doubling time**, the fleet is still under **100 million** in 2050.
  - **Economic consequence:** Society almost certainly experiences a **5–15 year "messy middle"** where white-collar cognitive wages face immediate pressure while physical trades (electricians, construction, maintenance, robotics installation) temporarily boom.
- **Mineral bottlenecks at 200M robots/yr steady replacement:**
  - **Aluminum (4.4%)** and **Copper (5.2%)** of current global production are manageable on their own (though grid + datacenter electrification creates joint copper competition).
  - **Lithium (45.5%)** and especially **NdPr Rare Earths (160% of global supply!)** are genuine hard bottlenecks for current designs.
  - **Crucial verdict:** Both are **chemically/electromagnetically substitutable** (Na-ion or swappable batteries; ferrite, induction, or switched-reluctance motors). Therefore, scarce minerals create a **design pivot and buildout delay**, *not* a permanently high steady-state robot cost floor.

---

## 4. Food ("Speed of Light" vs. Paradigm Shift) & Shelter (Structure vs. Land)

![Food and Shelter Physical Ceilings](figures/fig4_food_and_shelter_ceilings.png)

### Food: Scaling Biology vs. Bypassing Photosynthesis (`food.py`, `A-008`–`A-009`)
Explicitly accounting for **growing-season canopy capture** (~45–50% of annual solar insolation in temperate zones) alongside photosynthetic conversion (Zhu, Long & Ort 2008/2010):
- **Global average cropland (net delivered after livestock feed & losses):** ~6 people/ha (~4.50 \$/person/day retail average).
- **Modern high-yield corn (12 t/ha):** ~40 people/ha (~1.80 \$/day staple supply).
- **Open-field photosynthesis "speed of light":** C3 theoretical limit = **~159 people/ha**; C4 theoretical limit = **~207 people/ha** (~2.5× current world-record yields, ~5× commercial corn). Pushing beyond this in open fields is physically impossible due to sunlight and RuBisCO biochemistry.
- **The Paradigm Shift (Solar PV + Electro-Fermentation):** Solar panels harvest sunlight **365 days/year** on non-arable desert land (2,100 kWh/m²/yr) at ~25% PV efficiency (× 0.50 ground-coverage ratio) feeding electro-chemical/H₂ + microbial precision fermentation (~35% electric-to-edible efficiency):
  - Yield jumps to **~722 people/ha** (~3.5× the open-field C4 speed of light, and ~120× global cropland average!).
  - Feeding **10 billion people** (3,000 kcal/day supply) requires **~4.15 TW** of electricity (~21% of today's primary power) and just **13.9 million ha** (<1% of today's 1.5B ha cropland!).
  - Electricity cost is just **\$0.23/person/day** at \$0.023/kWh; total cost floor including bioreactors, nutrients, and logistics lands around **\$1.08/person/day** (dropping to **\$0.57/day** under fusion).
  - *Implication:* Basic nutrition becomes ultra-cheap and land-unconstrained, while traditional open-field agriculture and pasture-raised meat shift into **premium / cultural / positional goods**.

### Shelter: Reproducible Atoms vs. Irreducible Positional Land (`shelter.py`, `A-010`)
Decomposing a standardized 100 m² home into reproducible materials, construction labor/soft costs, and positional land:
- **Rural / New-City Abundant Land:** Robotic construction and cheaper materials slash upfront cost from **\$200k → \$75k** (**\$1,190/mo → \$427/mo**)—a **64% collapse**!
- **Prime Urban Core** (e.g., coastal/global cities): Even if physical structure cost drops by **75%** (\$280k → \$70k), total cost falls only **16%** (\$1,280k → \$1,070k), and **positional land climbs from 78% to 93% of total value** (holding land fixed in real 2026 terms!).
- *Preview of Module 2:* Once rising capital wealth bids for fixed prime locations, **prime urban housing prices may actually *rise*** even as rural/abundant shelter becomes dirt cheap!

---

## Open Questions & Handoff to Module 2

Module 1 establishes the physical boundary conditions. Next, **Module 2 (Macroeconomic Production, Prices & Capital Concentration)** will use these cost floors to answer:
1. When cognitive labor drops to ~\$0.0003/hr and physical labor to ~\$0.17–\$0.68/hr, what happens to the **labor share vs. capital/land rent share** under different elasticities of substitution?
2. Under **Singleton vs. Oligopoly vs. Commoditized Intelligence**, who captures the surplus—frontier lab owners, energy/compute owners, or positional-land owners?
3. How large can the **"human-authenticity / chess economy"** grow, and does Baumol's cost disease + positional-good inflation leave non-capital-owners better or worse off *before* redistribution?

---

*Interactive exploration:* Open [results/module1/module1_explorer.html](../results/module1/module1_explorer.html) locally in a browser, or inspect raw numbers in [results/module1/summary.json](../results/module1/summary.json) and [results/module1/scenario_table.csv](../results/module1/scenario_table.csv).
