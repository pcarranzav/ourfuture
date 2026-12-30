# Decisions & Assumptions Log

This living document tracks every structural decision (`D-xxx`) and modeling assumption (`A-xxx`) in `ourfuture`, along with who made it (`Human`, `Agent`, or `Joint`), why it was made, and how sensitive downstream conclusions are to changing it.

## Legend

- **Owner:** `Human` (project author), `Agent` (AI collaborator), or `Joint` (co-decided in discussion).
- **Status:** `Active` | `Provisional` | `Open` | `Superseded`
- **Sensitivity:** `Low` | `Medium` | `High` (how much key conclusions shift if this assumption changes).

---

## Project & Scope Decisions (`D-xxx`)

| ID | Date | Owner | Status | Decision | Rationale |
|---|---|---|---|---|---|
| `D-001` | 2026-12-30 | Human | Active | Start by modeling the **near-to-medium term (next ~20–30 years: transition + early post-singularity)**, then extend toward the **long-term (50–100+ years)** over time. | Grounding the messy transition first avoids jumping straight to abstract steady-state sci-fi while keeping long-run ceilings in view. |
| `D-002` | 2026-12-30 | Human | Active | Assume **ASI is broadly aligned/controllable by human principals** for baseline modeling; exclude $p(\text{doom})=1$ / adversarial takeover scenarios for now. | Isolates the economic, physical, and human game-theoretic dynamics. "AI as independent strategic actor" may be added later as a separate branch. |
| `D-003` | 2026-12-30 | Joint | Active | Use a **4-module layered modeling architecture**: (1) Physical Cost Floors, (2) Macro Production & Distribution, (3) Transition Dynamics & Demographics, (4) Game Theory & Geopolitics. | Allows progressive layering of 1st-, 2nd-, and higher-order effects while validating each layer independently. |
| `D-004` | 2026-12-30 | Human | Active | Publish as an open, MIT-licensed repository with public planning in `docs/plans/`, evergreen docs in `docs/`, private handover notes in gitignored `context.md`, and strict PII/secret hygiene. | Encourages clear writing, reproducible science, and future interactive/visual communication. |
| `D-005` | 2026-12-30 | Agent | Active | Implement models in modular Python (`src/ourfuture/`) managed with `uv`, exporting machine-readable JSON/CSV results, static publication plots, and interactive HTML charts, verified by `pytest`. | Ensures reproducibility, dimensional discipline, and easy reuse in future web/blog visualizations. |

---

## Module 1: Physical Cost Floors Assumptions (`A-xxx`)

| ID | Date | Owner | Status | Sensitivity | Assumption | Rationale / Source Basis |
|---|---|---|---|---|---|---|
| `A-001` | 2026-12-30 | Agent | Provisional | High | **Energy remains CapEx-dominated even under fusion.** We model LCOE via capital recovery factor (CRF) + fixed/variable O&M + fuel + grid/firming/cooling overhead, rather than setting fusion electricity to \$0/kWh. | Like solar and fission, zero/negligible fuel cost does not eliminate capital, land, magnets/materials, transmission, or thermal rejection costs. |
| `A-002` | 2026-12-30 | Agent | Provisional | High | **Four physical energy regimes** are parameterized: `Current_2026` (~\$0.06–0.08/kWh firm), `Abundant_Solar_BESS` (~\$0.015–0.030/kWh firm), `NOAK_Fission` (~\$0.035–0.060/kWh), and `Mature_Fusion` (~\$0.010–0.035/kWh depending on CapEx/kW). | Captures both the "no-fusion" abundant-solar learning curve and optimistic fusion without assuming magic free power. |
| `A-003` | 2026-12-30 | Agent | Provisional | Medium | **Planetary waste-heat ceiling** is modeled using first-order radiative forcing ($\Delta F = P_{\text{waste}} / A_{\text{Earth}}$, climate sensitivity $\lambda \approx 0.8\text{ K}/(\text{W/m}^2)$, i.e., ~3°C per $3.7\text{ W/m}^2$). | Establishes an Earth-surface thermodynamic ceiling (~640 TW for +1°C warming from direct waste heat alone, ~30x current ~20 TW primary power). Relevant for long-run compute/industry scaling. |
| `A-004` | 2026-12-30 | Joint | Provisional | High | **Two-tier compute economics:** Baseline human-equivalent cognition (modeled as tokens/hr at frontier-2026 capability) falls toward energy + amortized silicon cost, while *frontier* superintelligent search remains demand-elastic (Jevons absorption). | Separates cheap commodity automation of existing desk work from scarce frontier compute that concentrates strategic power. |
| `A-005` | 2026-12-30 | Agent | Provisional | High | **Compute hardware cost floor:** Modeled bottom-up from inference energy (J/token), electricity price, chip CapEx/W, utilization (60–85%), PUE (1.08–1.25), and 3–5 yr hardware depreciation; compared against Landauer limit ($k_B T \ln 2 \approx 2.87\times 10^{-21}\text{ J/bit}$ at 300 K) as the ultimate physical floor. | Distinguishes realistic 20-year CMOS/photonic floors from theoretical reversible-computing limits. |
| `A-006` | 2026-12-30 | Agent | Provisional | High | **General-purpose humanoid/industrial robot BOM floor:** ~60 kg system mass; raw materials ~\$700–\$1,800 (aluminum/steel, copper windings, rare-earth magnets, Li-ion battery, silicon/sensors); automotive-scale manufacturing unit cost modeled from \$50k (early) down to \$5k–\$15k (mature mass scale), amortized over 15,000–30,000 operating hours. | Grounds physical labor cost floors in real material mass and automotive manufacturing learning curves rather than arbitrary guesses. |
| `A-007` | 2026-12-30 | Agent | Provisional | High | **Robotic buildout lag & material bounds:** Global scaling from $10^5$ to $10^9$ general-purpose robots is constrained by factory doubling time (1.0–2.5 yr) and critical mineral supply (copper, lithium, NdFeB rare earths), creating a multi-year transition lag behind software/cognitive automation. | Explains why cognitive and physical automation decouple in time during the 20–30 year transition. |
| `A-008` | 2026-12-30 | Joint | Provisional | Medium | **Open-field agriculture "speed of light":** Modeled from incident solar insolation (~1,600 kWh/m²/yr mid-latitude arable average), growing-season active canopy solar fraction (~45–50% of annual sunlight), theoretical photosynthetic efficiency ceiling (~4.6% C3 / ~6.0% C4 of growing-season solar, Zhu/Long/Ort), and edible harvest index (~0.50–0.55). | Formalizes why open-field crop yields hit a hard ~2–3× ceiling above top record yields (~4–5× commercial corn) due to sunlight, seasonal canopy limits, and RuBisCO biochemistry. |
| `A-009` | 2026-12-30 | Agent | Provisional | High | **Food paradigm shift (Solar-to-Food):** Modeled via PV electricity (~22–28% solar-to-electric) $\times$ electro-chemical/H₂ + precision fermentation conversion efficiency (~25–45% electric-to-edible calories), yielding ~5–12% overall solar-to-calorie efficiency (5–10x open-field agriculture per hectare). | Separates scaling within biology from bypassing photosynthesis with cheap energy—crucial for assessing whether land/food remains scarce. |
| `A-010` | 2026-12-30 | Agent | Provisional | High | **Shelter decomposed into reproducible structure vs. non-reproducible positional land:** Structure cost is modeled from embodied materials (concrete, steel/timber, glazing, MEP) + automated labor; prime/positional land has near-zero physical supply elasticity (except via vertical density / transit speed). | Sets up Module 2's core distinction between deflating material necessities and inflating positional goods. |
| `A-011` | 2026-12-30 | Agent | Provisional | Medium | **All monetary figures are expressed in constant 2026 USD**, ignoring monetary inflation/deflation mechanics until Module 2/3. | Keeps Module 1 focused strictly on real physical resource and cost ratios. |
| `A-012` | 2026-12-30 | Agent | Open | Medium | **Space-based compute, orbital solar, and asteroid mining** are noted as boundary conditions when Earth limits are hit, but excluded from the baseline 20–30 year cost floors. | Consistent with `D-001` (focus on 20–30 yr transition first; unlock off-world scaling in the 50–100+ yr extension). |
