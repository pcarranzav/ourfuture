# Module 1: Physical Cost Floors ("Speed of Light" Ceilings) — v1.2

> **Purpose:** Before modeling wages, inequality, Universal Basic Income (UBI), or geopolitics (Modules 2–4), we establish from first principles what *physics and engineering* allow to become abundant—and what stays stubbornly scarce even with aligned Artificial Superintelligence (ASI), across both Organisation for Economic Co-operation and Development (OECD) and developing economies.
>
> All parameters and assumptions are logged in [decisions-and-assumptions.md](decisions-and-assumptions.md) (`A-001`–`A-015`), every acronym and technical term is defined in [glossary.md](glossary.md), and all figures/tables are reproduced deterministically via `uv run python scripts/run_module1.py`.

---

## Executive Summary

| Physical Pillar | 2026 OECD Baseline | Constrained Transition | Abundant Solar (No Fusion) | Fusion / Post-Scarcity | What Remains Scarce? |
|---|---:|---:|---:|---:|---|
| **Firm Electricity** | $0.078/kWh (55 W/m²) | $0.056/kWh (45 W/m²) | $0.040/kWh (13 W/m²)* | $0.016/kWh (1,800 W/m²) | Capital Expenditure (CapEx), 24/7 firming, Earth Terawatts Electric (TW_e) heat wall |
| **Cognitive Labor** (50k tok/hr; 10× agentic) | $0.085/hr ($0.85) | $0.0037/hr ($0.037) | $0.00030/hr ($0.0030) | $0.000016/hr ($0.00016) | Frontier Research and Development (R&D) & Jevons search compute |
| **Physical Labor** (1 human-equiv-hr) | $19.08/hr | $2.79/hr | $0.68/hr | $0.18/hr | Buildout lag (5–15 yrs), Neodymium-Praseodymium (NdPr) & cross-pillar Copper |
| **Food Supply** (3,000 kcal/day) | $1.80/day (40 ppl/ha) | $1.40/day (91 ppl/ha) | $1.05/day (109 ppl/ha)* | $0.76/day (4,484 ppl/ha) | Pasture meat, artisanal/terroir crops & land |
| **Freshwater** (coastal Seawater Reverse Osmosis (SWRO)) | $0.77/m³ | $0.67/m³ | $0.33/m³* | $0.24/m³ | Inland gravity lift (3.6 kWh/m³/km) & pipelines |
| **Shelter — OECD Rural 100 m²** (non-depr. land) | $1,560/mo (11.4% land) | $890/mo (17.6% land) | $456/mo (29.4% land) | $307/mo (36.8% land) | Embodied energy (≈110 MWh_th), site utilities |
| **Shelter — Global Prime Urban 100 m²** | $7,972/mo (77.2% land) | $6,138/mo (85.2% land) | $4,624/mo (92.8% land) | $3,625/mo (94.7% land) | **Irreducible positional land** & zoning caps |
| **Core 4-Commodity Physical Floor (OECD Std.)**† | **$707/mo** | **$419/mo** | **$228/mo** | **$152/mo** | Location, status, healthcare, retail/grid, human attention |
| **Developing Local Subsistence Floor**‡ | **$153/mo** | **$131/mo** | **$94/mo** | **$70/mo** | Higher Weighted Average Cost of Capital (WACC, +2% risk premium), local infrastructure |
| **Developing Upgraded Physical Floor (OECD Std.)**‡ | **$407/mo** | **$317/mo** | **$224/mo** | **$153/mo** | Capital-goods diffusion, grid/financing convergence |

*\*In `Abundant_Solar_No_Fusion`, general grid loads pay sunbelt diurnal-firm 24/7 power ($0.040/kWh, 13 W/m²; high-latitude winter multi-day droughts still require nuclear/gas/seasonal backup), while flexible industrial loads (coastal SWRO desalination and optional electro-fermentation) draw from co-located sunbelt solar ($0.022/kWh, 19 W/m²). Staple food stays on automated bio-optimized open-field crops ($1.05/day) rather than pricier solar electro-fermentation ($1.26/day, 349 ppl/ha), which serves as a physical famine backstop and animal-feed/protein disrupter.*  
*†Core 4-Commodity Physical Input Floor (OECD-Standard) = 30.42 days of 3,000 kcal/day food + 40 m² share of a 100 m² modern abundant-land home (2.5-person OECD household) + 300 kWh/mo wholesale firm electricity + 6.1 m³/mo coastal desalinated water (constant 2026 USD). This measures the **upstream physical input floor** of core necessities—not full household living expenses (it excludes healthcare, transport, residential distribution tariffs, consumer durables, childcare, and taxes).*  
*‡Developing-World trajectories model a +2% real WACC risk premium above OECD (9% → 8% → 7% → 6%), $8k abundant-land plots, and strong sunbelt solar (29% Capacity Factor (CF)): **Local Subsistence** tracks 20 m²/person basic shelter, 80 kWh/mo, 100 L/day, and local staples ($1.30 → $0.72/day); **Upgraded (OECD Std.)** tracks 40 m²/person modern insulated shelter, 300 kWh/mo, and 200 L/day SWRO in a developing country.*

> **Global Scope Check (OECD vs. Developing World Across Regimes):** Because developing construction labor is already inexpensive today ($200/m² vs. $1,200/m² in OECD), `Constrained Transition` deflates OECD physical input floors by **−41%** ($707 → $419/mo) while Developing Local Subsistence drops only **−14%** ($153 → $131/mo). By `Abundant Solar` and `Fusion`, sunbelt solar, automated agriculture, prefab materials, and deeper capital markets cut Developing Local Subsistence by **−39% to −55%** ($94 → $70/mo) and pull an **Upgraded OECD-standard physical input floor** in a developing country down from **$407 → $224 → $153/mo**—meaning today's local subsistence outlay eventually buys the physical inputs of an OECD-standard home, diet, power, and water supply.

**Three headline insights for Module 2 (Macroeconomics):**

1. **The OECD-standard 4-commodity physical input floor can deflate ≈68% without fusion** ($707/mo → $228/mo; 2040s sensitivity band **$157–$512/person/mo**), and **≈78% with compact fusion** ($152/mo)—converging globally toward today's developing-world subsistence floor ($153/mo).
2. **Cognitive and physical automation decouple in time by 5–15 years.** Raw marginal cognitive inference tokens are *already* ≈650× cheaper than US wages (≈140× cheaper than global median cognitive wages) at 50k tokens/hr—even before upstream reliability, verification, and R&D markups—whereas cohort scaling of physical robots to ≈900M units takes until **2042–2048** under aggressive-to-baseline doubling.
3. **Abundance does not eliminate scarcity—it concentrates it.** As reproducible goods (tokens, calories, coastal water, manufactured structures) deflate toward physical/CapEx floors, **positional goods** (prime urban/coastal land, status, authentic human attention) absorb an overwhelming share of total expenditure.

---

## 1. Energy Cost Floors & Earth's Waste-Heat Ceiling

![Energy LCOE and Planetary Waste Heat](figures/fig1_energy_lcoe_and_waste_heat.png)

### Key Mechanics (`energy.py`, `A-001`–`A-003`, `A-013`)

Electricity Levelized Cost of Electricity (LCOE) is modeled bottom-up using the Capital Recovery Factor (CRF) $\text{CRF}(r, N) = \frac{r(1+r)^N}{(1+r)^N - 1}$, Capacity Factor (CF), Fixed Operations and Maintenance (FOM), and Variable Operations and Maintenance (VOM):

```math
\text{LCOE} = \frac{\text{CapEx} \cdot \text{CRF}(r, N) + \text{FOM}}{\text{CF} \cdot 8760} + \text{VOM} + \text{Fuel} + \text{Firming + Grid}
```

- **Sunbelt Diurnal-Firm Solar + Battery Energy Storage System (BESS) vs. flexible solar:** Co-located flexible sunbelt Solar+BESS (≈92% uptime, 6h storage) hits **$22/MWh ($0.022/kWh)**. Delivering **sunbelt diurnal-firm 24/7 wholesale power** (bottom-up 14h BESS at $65/kWh over 15 yrs, 85% Round-Trip Efficiency (RTE), 1.45× Photovoltaic (PV) overbuild, and $8/MWh High-Voltage Direct Current (HVDC) transmission) lifts the floor to **$40/MWh ($0.040/kWh)**. *Climate & retail boundary:* 14h BESS solves diurnal cycling in sunbelt latitudes; high-latitude temperate winters (*Dunkelflaute* multi-day wind/solar lulls) still require SMR nuclear, long-distance HVDC, or seasonal backup (captured in our `$0.057–$0.093/kWh` conservative band), and residential retail distribution tariffs sit above wholesale generation.
- **Why fusion is not literally "free energy":** Even with negligible fuel ($0.0003–$0.0005/kWh), conventional-CapEx Deuterium-Tritium (D-T) fusion ($2,800/kW including Interest During Construction (IDC) and periodic first-wall replacement) lands at **$39/MWh**—virtually tied with 24/7 firm Solar+BESS (and below Nth-of-a-Kind (NOAK) Small Modular Reactor (SMR) fission at **$57/MWh**). Only breakthrough compact fusion ($1,000/kW) drops to **$16/MWh**.
- **Fusion's real superpower is land power density:** Compact fusion delivers **1,800 W_e/m²** vs. **13–19 W_e/m²** for sunbelt solar PV (≈100× less land)—decisive for dense cities, shipping, heavy industry, and off-world expansion.
- **Earth's waste-heat ceiling is 2.6× tighter in delivered electricity (TW_e) than Terawatts Thermal (TW_th):** Because a thermal plant at efficiency $\eta_{\text{th}}$ injects $1/\eta_{\text{th}}$ watts of total heat (cooling towers plus end-use dissipation) per delivered electric watt, equilibrium warming follows:

```math
\Delta T_{\text{waste}} \approx \lambda \cdot \frac{P_{\text{thermal}}}{A_{\text{Earth}}}, \qquad P_{\text{thermal}} = \frac{P_{\text{electric}}}{\eta_{\text{th}}}, \qquad \lambda = 0.81\,\text{K}/(\text{W/m}^2)
```

- Today's ≈19.5 TW_th primary power (≈3.5 TW_e electricity) adds only ≈0.03°C of direct waste heat.
- Reaching **+1.0°C of global warming from direct heat alone** occurs at **630 TW_th**—which allows only **≈239 TW_e** of 38%-efficient D-T fusion/fission (or **≈378 TW_e** with 60%-efficient direct conversion). Regional continental warming binds even earlier.
- *Albedo subtlety:* Desert Solar PV ($\alpha_{\text{desert}} = 0.35 \to \alpha_{\text{PV}} = 0.10$ at $\eta_{\text{PV}} = 0.25$) is **not** zero-heat: it adds $(\alpha_{\text{desert}} - \alpha_{\text{PV}})/\eta_{\text{PV}} \approx 1.0\text{ W}_{\text{th}}/\text{W}_e$, reaching +1.0°C around **≈630 TW_e** (2.6× higher headroom than D-T fusion, approaching zero only over dark surfaces or with sub-bandgap Infrared (IR) reflectors).

---

## 2. Cognitive vs. Physical Labor Cost Floors

![Cognitive and Physical Labor Cost Floors](figures/fig2_labor_cost_floors.png)

### Cognitive Labor (`compute.py`, `A-004`–`A-005`)

Modeling marginal inference cost from Information Technology (IT) energy/token, Power Usage Effectiveness (PUE), electricity price, cluster CapEx/W (servers + Datacenter (DC) shell, Mechanical, Electrical, and Plumbing (MEP), and cooling), and realistic hyperscale non-energy Operating Expenditure (OpEx, 4–5% of CapEx/yr):

- **2026 Frontier Cluster** (2.0 J/token, `3e12` bit-ops/token, $45/W, 60% util, $0.078/kWh): **$1.69 / 1M tokens** marginal cost (**$0.085/hr** at 50k tokens/hr, or **$0.85/hr** under 10× heavier 500k tokens/hr agentic verification)—already **649× cheaper** than a $55/hr US knowledge worker and **142× cheaper** than a $12/hr global median cognitive worker. Hardware CapEx & datacenter OpEx account for **96.9%** of marginal cost today, not electricity.
- **Abundant Solar + Mature Silicon** (0.05 J/token, `3e11` bit-ops/token, $10/W, 80% util): **$0.0057 / 1M tokens** (**$0.00029/hr** baseline; **$0.0029/hr** heavy agentic)—nearly **200,000× cheaper** than US cognitive labor and **42,000× cheaper** than global median cognitive labor.
- **Thermodynamic headroom:** Even our near-floor photonic / Complementary Metal-Oxide-Semiconductor (CMOS) regime (0.005 J/token across `1.2e11` bit-ops/token = $4.2 \times 10^{-14}\text{ J/bit-op}$, requiring both ≈15× hardware and ≈25× algorithmic sparsity gains) sits about $1.5 \times 10^7$ times above the 300 K **Landauer limit** ($k_B T \ln 2 \approx 2.87 \times 10^{-21}\text{ J/bit}$).
- **Important scope boundary:** These figures measure *raw marginal inference tokens*—not end-to-end deployed AI reliability. Multi-step verification overhead (modeled via our 10× agentic band), workflow integration, liability, upstream frontier training R&D amortization, and market markups (Singleton vs. Oligopoly vs. Commodity) are modeled in **Module 2**.

### Physical Labor (`robotics.py`, `A-006`)

A ≈60 kg general-purpose dexterous robot has a bottom-up **raw material Bill of Materials (BOM) floor of ≈$1,050** (24 kg structural frame, 6 kg copper, 2 kg Neodymium-Iron-Boron (NdFeB) magnets containing 0.6 kg NdPr, 12 kg / 2.5 kWh Li-ion pack containing ≈0.25 kg Li metal, 12 kg gears/bearings, 4 kg sensors/compute).

- **2026 Early Commercial Humanoid** ($75k CapEx, 0.6× human speed, $0.038/hr control compute): **$19.08/human-equiv-hr**—competitive with US/OECD factory labor ($28/hr), *not* global median ($5.50/hr) or developing-world ($2–$4/hr) physical labor.
- **2035 Automotive-Scale Robot** ($18k CapEx, 1.05× speed): **$1.31/human-equiv-hr**—undercuts both OECD and global median wages.
- **Abundant Solar + Mass Robotics** ($12k CapEx, 1.2× speed): **$0.68/human-equiv-hr**.
- **Robotic Self-Manufacturing Bare Hardware Floor** ($5k CapEx, 1.5× speed, $0.016/kWh): **$0.18/human-equiv-hr** (all-in deployed cost including tooling, integration, and supervision spans **$0.18–$2.38/hr** in our 2040s sensitivity band).

---

## 3. Physical Buildout Lag & Critical Mineral Budgets

![Robotics Buildout and Mineral Bottlenecks](figures/fig3_robotics_buildout_and_minerals.png)

Even once unit economics fall below $1/hr, **atoms scale far slower than bits** (`A-007`):

- **Exact cohort factory scaling lag:** Starting from 50,000 commercial humanoids/yr in 2026, using a continuous logistic production Ordinary Differential Equation (ODE) capped at 300M units/yr (≈3× global auto output) and exact 5-year cohort retirement:
  - **Fast scaling (1.0-year doubling):** Fleet crosses **900M active robots** (≈100% of global human *physical* labor-hours across ≈2B physical workers) in **2042** (635M in 2040).
  - **Baseline scaling (1.5-year doubling):** Crosses 900M in **2048** (73M in 2040; 1.19B in 2050).
  - **Constrained scaling (2.5-year doubling):** Reaches only **110M** by 2050.
  - **Economic consequence:** Society faces a **5–15 year "messy middle"** where cognitive wages face immediate displacement while physical trades temporarily boom—and developing economies with $2–$5/hr physical labor face automation waves years *after* high-wage OECD economies.
- **Ramp-up virgin mining vs. closed-loop steady state (at 200M robots/yr):**
  - **NdPr Rare Earths (160% of current global supply during virgin ramp)** is a hard near-term wall for permanent-magnet designs, dropping to **32%** once 80% closed-loop recycling matures—and is fully bypassable via ferrite, induction, or switched-reluctance motors.
  - **Lithium (22.7% virgin ramp for one 2.5 kWh pack; 3.4% steady-state recycled)** is manageable and substitutable via Na-ion or tethered/swappable packs.
  - **Cross-pillar Copper crunch:** Robots alone need only **1.2 Mt/yr** (5.2% of today's 23 Mt/yr supply; 0.8% recycled), *but* concurrent grid/solar expansion (+12 Mt/yr) and Artificial Intelligence (AI) datacenters (+2.5 Mt/yr) lift combined demand to **≈38.7 Mt/yr (≈1.7× current global supply)**—making copper mining lead times and aluminum substitution a genuine transition-decade bottleneck.

---

## 4. Food ("Speed of Light" vs. Real Demand) & Shelter (OECD, Developing & Positional Land)

![Food and Shelter Physical Ceilings](figures/fig4_food_and_shelter_ceilings.png)

### Food: Photosynthesis Ceiling, Real Human Demand, and the Fermentation Backstop (`food.py`, `A-008`–`A-009`)

Explicitly accounting for temperate **growing-season canopy capture** (45–50% of annual sunlight) and Zhu, Long & Ort (2008/2010) C3/C4 photosynthetic limits—while keeping real consumer preferences in view:

- **Global average cropland (net delivered after feed & losses):** ≈6 people/ha ($4.50/person/day retail mixed diet benchmark).
- **Modern high-yield corn (12 t/ha):** ≈40 people/ha ($1.80/person/day wholesale staple supply).
- **Automated Open-Field Crops (Robotic + Bioengineering, 2040s baseline diet):** Pushing biology closer to its photosynthetic limit alongside robotic tractors/harvesters reaches **≈109 people/ha** at **$1.05/person/day** (requiring only ≈6% of current cropland for 10B people's plant staples). Because automated open-field grains, fruit, and vegetables remain *both* cheaper and strongly preferred by consumers over microbial substitutes, traditional agriculture remains the baseline human staple diet.
- **Temperate open-field photosynthesis "speed of light":** C3 limit = **159 people/ha** ($0.95/day); C4 limit = **207 people/ha** ($0.85/day; ≈5× commercial corn, ≈2.5× world-record yields; tropical multi-crop can reach ≈350–400 people/ha).
- **The Physical Backstop & Protein/Feed Disrupter (Energy + Direct Air Capture (DAC) Fermentation):** Reconciling PV land power density with `energy.py` (18.57 W_e/m² co-located flexible solar at $0.022/kWh) and adding **700 kWh/person/yr** for DAC $\text{CO}_2$ (≈400 kg $\text{CO}_2$/person/yr) plus 2 m²/person bioreactor footprint:
  - **Solar PV + Fermentation + DAC** achieves **349 people/ha** (≈1.7× the temperate C4 ceiling, ≈62× global cropland average) and could feed 10B people on **28.7M ha** (<2% of current cropland) using **4.95 TW_e** at **$1.26/person/day**.
  - Because $1.26/day is *above* automated open-field crops ($1.05/day), people will not switch from bread/rice/produce to fermented staples—instead, solar electro-fermentation acts as (1) a **hard physical ceiling against famine** and (2) an invisible supply-chain disrupter for **high-land-footprint animal protein & dairy** (livestock/aquaculture feed, whey/casein, fats, where traditional costs are $5–$15/day).
  - Compact **Fusion + Precision Fermentation + DAC** decouples food from sunlight entirely: bioreactor floor space dominates land at **4,484 people/ha** (2.2M ha for 10B people, 4.14 TW_e, **$0.76/person/day**), finally undercutting traditional costs outright while pasture-raised meat and artisanal/terroir food remain premium positional goods.

### Shelter: OECD vs. Developing World vs. Irreducible Positional Land (`shelter.py`, `A-010`)

Correctly amortizing depreciating structure & site utilities via $\text{CRF}(r, 40\text{ yr}) + 0.012$ (1.2%/yr physical maintenance) while applying pure opportunity-cost carry ($r \cdot V_{\text{land}}$) to non-depreciating land (for a 100 m² home with ≈110 MWh_th embodied energy):

- **Developing-World Rural / Peri-Urban (2026 → Robotic):** Local construction labor ($200/m²), basic materials ($280/m²), $5k utilities, and $8k land yield **$61k upfront** ($524/mo at 9% WACC → **$105/person/mo** at 20 m²/person). Under Robotic Abundance (prefab materials $210/m², labor $110/m², $4k utilities, 7% WACC), upfront cost drops **28%** to **$44k** ($308/mo → **$62/person/mo**, positional land rising from **13.1% to 18.2%**)—a smaller percentage cut than OECD because local labor was already inexpensive, while an upgraded modern 40 m²/person home drops from **$97k → $64k** ($335 → $181/person/mo).
- **OECD Rural / Abundant Land:** Robotic construction slashes upfront cost from **$220k → $85k** (monthly cost from **$1,560/mo** at 7% WACC → **$456/mo** at 5% WACC, and **$307/mo** under 4% WACC fusion).
- **Global Prime Urban Core:** Even when structure + utilities collapse by **74%** ($295k → $78k), upfront cost falls only **17%** ($1,295k → $1,078k) and **positional land climbs from 77.2% to 92.8% of total value** (94.7% under Fusion; rural land share reaches **36.8%** under Fusion). Note that urban land inelasticity combines irreducible geography with institutional zoning / Floor Area Ratio (FAR) caps.
- *Preview of Module 2:* Once rising capital wealth bids up fixed prime locations, **prime urban housing prices may rise** even as abundant-land shelter becomes globally affordable.

---

## 5. Freshwater Ceilings & 2040s Sensitivity Bands

![Freshwater Ceilings and 2040s Sensitivity Bands](figures/fig5_water_and_sensitivity.png)

### Freshwater & Desalination (`water.py`, `A-014`)

- **Coastal abundance:** SWRO has a thermodynamic minimum of **1.06 kWh/m³** (50% recovery) and practical energy use of 2.1–3.2 kWh/m³. Under co-located abundant solar, coastal freshwater drops to **$0.33/m³** ($0.24/m³ with fusion)—meaning 100% desalinated municipal supply (200 L/person/day) for **10 billion people** needs only **≈0.22 TW_e** (<1% of global primary power) and costs just **≈$2/person/month**!
- **Inland gravity ceiling:** Lifting water inland hits an inescapable gravitational floor ($2.724/\eta_{\text{pump}} \approx 3.63\text{ kWh/m}^3$ per 1,000 m elevation) plus pipeline CapEx and friction. Delivering water to an **inland arid city (+500 m, 300 km)** doubles cost to **$0.69/m³** (5.6 kWh/m³), and a **highland interior (+1,500 m, 600 km)** hits **$0.93/m³** (10.5 kWh/m³)—favoring coastal urbanization and closed-loop recycling inland.

### 2040s No-Fusion Sensitivity Bands (`scenarios.py`, `A-015`)

Rather than feeding brittle point estimates into Module 2, we bracket the 2040s no-fusion regime across Optimistic / Baseline / Conservative assumptions (WACC 4–7%, flexible vs. 24/7 high-BESS solar, 50k vs. 500k tokens/hr agentic loops, bare vs. all-in supervised robotics, coastal vs. inland water):

| Metric (2040s No-Fusion Band) | Optimistic | Baseline | Conservative | 2026 OECD Baseline | 2026 Developing Ref. |
|---|---:|---:|---:|---:|---:|
| **Electricity (Sunbelt Solar+BESS in 2040s)** | $0.022/kWh | $0.040/kWh | $0.093/kWh | $0.078/kWh | $0.090/kWh |
| **Cognitive Labor (raw marginal inference)** | $0.000076/hr | $0.00030/hr | $0.0135/hr | $0.085/hr | — |
| **Physical Robot Labor (human-equiv-hr)** | $0.18/hr | $0.68/hr | $2.38/hr | $19.08/hr | — |
| **Food Supply (3,000 kcal/day)** | $0.85/day | $1.05/day | $2.97/day | $1.80/day | $1.30/day |
| **Core 4-Commodity Physical Floor** | **$157/mo** | **$228/mo** | **$512/mo** | **$707/mo** *(OECD)* | **$153/mo** *(Subsist.)* |

Even under the **Conservative** no-fusion stress test, raw marginal cognitive tokens drop 6×–63×, physical robot labor undercuts OECD wages by >10×, and the OECD-standard core 4-commodity physical input floor falls ≈28% below 2026 OECD costs.

---

## Open Questions & Handoff to Module 2

Module 1 establishes the physical boundary conditions globally. Next, **Module 2 (Macroeconomic Production, Prices & Capital Concentration)** will consume these floor intervals across **both OECD and Developing economies** to model:

1. When cognitive labor falls to $0.00008–$0.013/hr and physical labor to $0.18–$2.38/hr, how do **labor share vs. capital/land rent share** evolve across elasticities of substitution?
2. Under **Singleton vs. Oligopoly vs. Commoditized Intelligence**, who captures the surplus—frontier lab owners, energy/compute owners, or positional-land owners?
3. How large can the **"human-authenticity / chess economy"** grow, and does positional-good inflation leave non-capital-owners better or worse off *before* redistribution—both in rich and developing nations?

---

*Interactive exploration:* Download or clone the repo and open [results/module1/module1_explorer.html](../results/module1/module1_explorer.html) locally in a browser (GitHub displays raw HTML source for `.html` files), or inspect raw data in [results/module1/summary.json](../results/module1/summary.json) and [results/module1/scenario_table.csv](../results/module1/scenario_table.csv).
