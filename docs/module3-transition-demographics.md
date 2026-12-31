# Module 3: Transition Dynamics & Demographics (2026–2101)

*Evergreen methodology, calibration, and results report for Module 3 of `ourfuture`. All underlying assumptions and structural choices are logged in [decisions-and-assumptions.md](decisions-and-assumptions.md) (`A-021`–`A-025`), and all acronyms and concepts are defined in [glossary.md](glossary.md).*

---

## Executive Summary

Modules 1 and 2 analyzed **steady-state equilibria**: the thermodynamic cost floors of energy, compute, robotics, food, water, and shelter ([Module 1](module1-physical-floors.md)) and the long-run factor shares, price scissors, and wealth concentration of a post-singularity economy ([Module 2](module2-macro-distribution.md)). Yet human societies do not teleport from 2026 to 2056. They must survive **the transition**—and then live through **multi-generational demographic divergence** across the rest of the 21st century.

Module 3 models four coupled transition mechanisms across both **Organisation for Economic Co-operation and Development (OECD)** developed economies and **Developing (Global South)** economies:

1. **The Bits-vs.-Atoms "Messy Middle" & Permanent Post-Work (2026–2056):** Software Artificial Superintelligence (ASI) deploys at datacenter speed (3–6 years), while physical robotics is bounded by factory buildout and Module 1's continuous logistic cohort Ordinary Differential Equation (ODE) (10–25 years). Traditional Material-sector jobs (cognitive + physical production) **collapse permanently** in OECD `Baseline_Messy_Middle` from **80.2%** to **8.0%** of the workforce (`85.8% → 19.9%` in Developing `Fast_ASI_Fast_Robots`). What happens to headline non-employment depends on the **Chess Economy**: under **Full Chess Absorption** (flexible wages in exclusively human services), two distinct frictional unemployment waves hit **10–21 years apart** (OECD `Baseline`: Wave 1 Cognitive **20.80%** in **2031**, Wave 2 Physical **33.36%** in **2046**, total peak **38.06%**, before fading as workers move into human services). Under **Capped / Superstar Chess Absorption** (`25%` OECD / `30%` Developing cap on viable paid human-service jobs, or voluntary Universal Basic Income (UBI) retirement), **non-employment does not come back down—it plateaus permanently at 67.0% in OECD** (`8.0%` Material + `25.0%` Chess Cap + `67.0%` Post-Work = `100.0%`; `51.2%` in Developing `Fast_ASI_Fast_Robots`).
2. **The Fiscal Scissors:** Legacy tax systems rely heavily on payroll and personal labor income taxes (`34%` effective rate on labor vs. `16%` on capital/land in OECD; `16%` vs. `10%` in Developing). As the economy-wide human labor share drops under near-perfect ASI substitutability, OECD total legacy tax revenue shrinks from **25.37%** to **18.18%** of Gross Domestic Product (GDP) right as automatic unemployment stabilizers surge—opening a **4.77% of GDP** legacy fiscal deficit by **2031** (widening to **5.72% of GDP** under permanent Capped Post-Work). Proactive tax-base modernization toward capital, compute, and positional land rents (`32%` OECD / `25%` Developing effective rate) eliminates the crunch and generates a **+9.71% of GDP** surplus by 2045 (**+8.52%** even under Capped Post-Work, available to fund UBI or Universal Basic Equity (UBE) dividends).
3. **Fisher Debt-Deflation & Household Balance-Sheet Bifurcation:** Even when physical goods get 5–7× cheaper in real terms, **nominal monetary policy determines whether fixed-dollar debt contracts survive**. Under a fixed-contract stress bound (no refinancing or non-recourse default) with a fixed money supply (`Fixed_Money_Deflation`), falling nominal material prices multiply real mortgage burdens **6.25×**, pushing an 80%-starting Loan-to-Value (LTV) abundant-land OECD rural/exurban homeowner to **562.2% LTV** (`25` underwater years). Even Nominal Gross Domestic Product (NGDP) `+5%/yr` targeting pushes OECD rural LTV to **192.2%** (`19` underwater years). Only Material Consumer Price Index (CPI) `+2%/yr` targeting prevents nominal debt-deflation (`80.0%` peak LTV, `0` underwater years—at the trade-off of higher *headline* CPI because surging urban land lifts housing rents); yet even under stable Material CPI, **Prime Urban Homeowner real equity surges 26.9×** by 2050 and **Diversified Capital Holder wealth rises 11.45×**, while a **Renting Knowledge Worker's** pre-redistribution real market wage falls to **0.425×** its 2026 level. In Developing economies, where Module 1 robotic prefab cuts local rural structure costs by `-32.1%` (vs. `-69.2%` in OECD), even `Fixed_Money_Deflation` peaks at **87.5% LTV** (`0` underwater years).
4. **Four 21st-Century Global Demographic Attractors (2026–2101):** Using an exact 21-cohort age-structured Leslie model initialized to 2026 United Nations (UN) World Population Prospects (WPP 2024) regional pyramids (`8.20B` total: `1.38B` OECD, `5.52B` Developing ex-Sub-Saharan Africa (SSA), `1.30B` SSA; initial median age `29.8` yrs, initial effective Total Fertility Rate (TFR) `2.24` identically across all four regimes), humanity diverges along four distinct trajectories depending on fertility, Radical Life Extension (RLE) / Longevity Escape Velocity (LEV), and cultural selection:
   - **`Baseline_AntiNatalist`** (Artificial Intelligence (AI) synthetic substitution + urban positional squeeze): demographic momentum carries humanity to a peak of **9.27B (2061)** before declining to **7.75B by 2101** (world median age **48.6**; OECD shrinks from `1.38B` to **0.78B** with **46.6%** aged 65+).
   - **`Abundance_Pronatalist`** (robotic childcare + abundant housing + UBE): fertility rebounds to TFR `2.25–2.50`, lifting world population steadily to **13.22B by 2101** (median age **37.5**).
   - **`Radical_Longevity_LEV`** (88% age-specific mortality drop centered on 2048 despite low fertility): humanity reaches **10.76B by 2101** (peak **10.95B in 2091**), creating a **hyper-aged gerontocracy** with global median age **59.4**, **44.0%** of humanity aged 65+, and **60.6%** of OECD citizens aged 65+.
   - **`Cultural_Selection_TwoGroup`** (15% high-TFR subgroup at `3.70` with `84%` intergenerational retention vs. 85% moving to regional low-TFR targets `1.00–1.60`): the high-fertility subgroup expands from `15.0%` to **32.7%** of humanity by 2101, lifting world effective TFR back above replacement (**2.23**) and stabilizing population at **9.09B**.

---

## 1. Methodology & Coupling to Modules 1 and 2

Module 3 couples directly to the physical buildout models of Module 1 (`src/ourfuture/module1/robotics.py`, `shelter.py`) and the 3-sector nested Constant Elasticity of Substitution (CES) equilibrium solver of Module 2 (`src/ourfuture/module2/production.py`), operating under the True-ASI baseline (`σ_c = 5.0`, `σ_p = 3.5`) established in `A-016`:

### 1.1 Coupled Bits-vs.-Atoms S-Curves (`trajectories.py`, `A-021`)

We simulate three transition speeds from `2026` to `2056` (`31` annual steps) for both OECD and Developing economies:

- **`Fast_ASI_Fast_Robots`:** Software cognitive ASI cost midpoint `2029.0` (`k = 0.85/yr`), robotics fleet doubling time `1.0 yr` (Module 1 ODE cap `300M/yr`), energy ramp midpoint `2038.0` (targeting `0.22×` fusion floor), Developing diffusion lags `1.5 yrs` (cognitive) / `3.5 yrs` (physical robots).
- **`Baseline_Messy_Middle`:** Cognitive ASI midpoint `2030.5` (`k = 0.70/yr`), robotics doubling time `1.5 yrs`, energy ramp midpoint `2037.0` (`0.51×` Abundant Solar floor), Developing lags `1.5 yrs` / `4.5 yrs`.
- **`Slow_Constrained_Rollout`:** Cognitive ASI midpoint `2033.0` (`k = 0.45/yr`), robotics doubling time `2.5 yrs` (constrained by mining, permitting, and grid delays), energy ramp midpoint `2043.0`, Developing lags `2.0 yrs` / `6.0 yrs`.

At each year $t$, the continuous state vector feeds directly into Module 2's 3-sector general equilibrium solver to compute instantaneous equilibrium output $Y_M(t)$, positional relative price $P_P(t)/P_M(t)$, Chess Economy ($H$) demand share, and target cognitive/physical human labor demand.

### 1.2 Reallocation Frictions & Fiscal Scissors (`labor_transition.py`, `A-022`, `A-023`)

In equilibrium, workers displaced from Material cognitive and physical tasks eventually migrate into human-authentic services (the Chess Economy, $H$) or retire onto capital transfers. In real time, however, sectoral employment adjusts with symmetric Mortensen-Pissarides search-and-matching frictions:

```math
U_g(t) = U_g(t-1)\bigl(1 - \gamma_{\text{realloc}}\bigr) + \max\!\bigl(0,\, E_g(t-1) - D_g^*(t)\bigr) - A_g(t)
```

where $g$ indexes the cognitive or physical displacement pool, $E_g(t-1)$ is actual lagged sectoral employment (preventing double-counting of unabsorbed hiring surges between Wave 1 and Wave 2), $A_g(t)$ tracks displaced workers absorbed by expanding sectors, and $`\gamma_{\text{realloc}} = 0.22/\text{yr}`$ in OECD (`0.17/yr` in Developing — corresponding to a `4.5 yr` / `5.9 yr` mean duration, or `2.8 yr` / `3.7 yr` half-life). Total frictional unemployment adds baseline natural unemployment (`4.5%` OECD / `6.5%` Developing), capped at `65%`.

Government fiscal balances compare two regimes:

- **Legacy Payroll-Dominated Tax System:** Taxes human labor income at $`\tau_L = 34\%`$ (OECD) / `16%` (Developing) and capital/land/monopoly rents at $`\tau_K = 16\%`$ (OECD) / `10%` (Developing). Core non-transfer public services (`25%` OECD / `13%` Developing of 2026 baseline GDP) exhibit Baumol cost pressure, scaling with real GDP elasticity `0.88`, while automatic unemployment stabilizers (`$18k/yr` OECD / `$2.4k/yr` Developing per unemployed worker) scale with `GDP^0.40`.
- **Proactive Capital/Rent Tax Reform:** Phases effective capital, compute, and positional land-rent taxation smoothly from legacy rates up to `32%` (OECD) / `25%` (Developing) between `2028` and `2035`.

### 1.3 Fisher Debt-Deflation & Household Balance Sheets (`debt_assets.py`, `A-024`)

Following Irving Fisher (1933), fixed-dollar debt contracts (30-year fixed-rate mortgages at `5.5%` nominal interest, `80%` initial LTV) respond drastically differently depending on which nominal anchor the central bank maintains during an automation-driven supply boom:

1. **`CPI_2pct_Target`:** Central bank expands money supply so the nominal price of the Material basket rises steadily at `+2%/yr` ($`P_M^{\text{nom}}(t) = 1.02^{t-2026}`$).
2. **`NGDP_5pct_Target`:** Central bank maintains `+5%/yr` Nominal GDP growth ($`P_M^{\text{nom}}(t) = 1.05^{t-2026} / \text{GDP}_{\text{mult}}(t)`$); whenever real 3-sector GDP growth exceeds `5%/yr`, material goods experience nominal deflation—eroding collateral values for leveraged physical structures.
3. **`Fixed_Money_Deflation`:** Fixed monetary base / hard-money regime obeying the identical 3-sector quantity equation ($`P_M^{\text{nom}}(t) = 1 / \text{GDP}_{\text{mult}}(t)`$); nominal material prices collapse inversely with real GDP, exploding the real burden of fixed nominal debts.

We track four household archetypes anchored directly to Module 1 `shelter.py` land/structure splits and robotic construction deflation rates (`OECD`: Prime Urban `77.2%` land / `22.8%` structure, Rural `11.4%` land / `88.6%` structure with `-69.2%` robotic deflation; `Developing`: Prime Urban `70.0%` land / `30.0%` structure, Rural `13.1%` land / `86.9%` structure with `-32.1%` deflation): **Prime Urban Homeowner**, **Abundant-Land Rural/Exurban Homeowner**, **Renting Knowledge Worker** (tracking pre-redistribution real cognitive wage income vs. 2026), and **Diversified Frontier Capital Holder**.

### 1.4 Exact 21-Cohort Leslie Demographics (`demographics.py`, `A-025`)

We track 21 five-year age brackets (`0–4`, `5–9`, …, `95–99`, `100+`) across three macro-regions (`OECD`: `1.38B`, `Developing_ex_SSA`: `5.52B`, `Sub_Saharan_Africa`: `1.30B`; World total = `8.20B`, initial median age `29.8` yrs). Baseline Gompertz age-specific mortality hazards are calibrated via numerical bisection so period life expectancy at birth ($e_0$) matches 2026 UN WPP 2024 baselines (`82.0`, `74.5`, and `63.0` years) to within `0.05` years. Infant mortality is applied exactly `1.0×` across birth-to-age-5 (consistent with the life table), and every 5-year step enforces exact cohort conservation (`pop(t+5) == survived_existing + survived_births`) with identical `2.24` starting global TFR across all four regimes.

---

## 2. The Messy Middle: Two-Wave Unemployment & Global Asymmetry

![Two-Wave Messy Middle Unemployment](figures/fig10_messy_middle_unemployment.png)

*Figure 10: Left (A): In OECD `Baseline_Messy_Middle`, cognitive displacement hits in 2029–2033 while physical robotic displacement hits 15 years later (2043–2048); under Full Chess Absorption frictional unemployment peaks at 38.1% and fades, whereas under a 25% Superstar/Post-Work cap non-employment plateaus permanently at 67.0% (8.0% Material + 25.0% Chess Cap + 67.0% Post-Work = 100%). Right (B): Faster automation produces shorter, sharper crises across both OECD and Developing economies.*

| Economy | Transition Path | Material Jobs (`2026→2056`) | Wave 1 Cog. Peak | Wave 2 Phys. Peak | Bits–Atoms Gap | Peak Frictional Unemp. | 2056 Post-Work (Capped) | Peak Legacy Deficit (Full / Capped) | Reformed Surplus (2045) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **OECD** | `Fast_ASI_Fast_Robots` | 80.2% → 8.0% | 24.29% (2029) | 37.58% (2039) | +10 yrs | **43.31%** (2039) | **67.0%** | 4.86% / 5.13% GDP | +12.28% (+10.05%) |
| **OECD** | `Baseline_Messy_Middle` | 80.2% → 8.0% | 20.80% (2031) | 33.36% (2046) | +15 yrs | **38.06%** (2046) | **67.0%** | 4.77% / 5.72% GDP | +9.71% (+8.52%) |
| **OECD** | `Slow_Constrained_Rollout` | 80.2% → 50.9% | 13.44% (2035) | 5.66% (2056) | +21 yrs | **17.94%** (2035) | **24.1%** | 4.16% / 4.34% GDP | +9.41% (+8.22%) |
| **Developing** | `Fast_ASI_Fast_Robots` | 85.8% → 19.9% | 7.22% (2030) | 49.95% (2045) | +15 yrs | **56.45%** (2045) | **51.2%** | 3.29% / 3.35% GDP | +9.95% (+9.89%) |
| **Developing** | `Baseline_Messy_Middle` | 85.8% → 60.4% | 6.24% (2033) | 16.02% (2053) | +20 yrs | **22.52%** (2053) | **14.7%** | 2.09% / 1.75% GDP | +7.79% (+7.79%) |
| **Developing** | `Slow_Constrained_Rollout` | 85.8% → 82.2% | 3.97% (2038) | 0.00% (none) | n/a | **10.47%** (2038) | **6.5%** | 1.46% / 0.94% GDP | +7.48% (+7.50%) |

### Key Insights from the Transition Curves

1. **A Temporary Blue-Collar Wage Window (2029–2041):** During the 10–15 year gap between cognitive collapse and full robotic fleet saturation, white-collar workers face severe displacement while electricians, plumbers, datacenter builders, and technicians remain scarce—partially absorbing displaced workers and temporarily reversing the college wage premium before Wave 2 robotics arrives in the 2040s.
2. **Speed Trades Off Severity vs. Duration:** `Slow_Constrained_Rollout` caps OECD peak unemployment at **17.94%** (less than half of `Fast_ASI_Fast_Robots`'s **43.31%**) because natural labor turnover and Chess-Economy absorption (`22%/yr`) keep pace with gradual automation—but it delays post-scarcity material abundance by over a decade.
3. **Asymmetric Developing-World Shock:** In the 2030s, Developing economies experience a targeted cognitive shock (**4–7%** displacement concentrated in urban graduates and BPO export sectors—eroding traditional white-collar development ladders). Their existential shock arrives in Wave 2: if cheap exportable robots diffuse quickly (`Fast_ASI_Fast_Robots`), physical displacement reaches **49.95%** (**56.45%** total unemployment) in 2045, exposing nations without domestic AI capital ownership to severe social instability (the direct input to Module 4's geopolitical game).

---

## 3. The Fiscal Scissors: Why Payroll Tax States Crack First

![Fiscal Scissors: Legacy Deficit vs. Capital-Tax Modernization](figures/fig11_fiscal_scissors.png)

*Figure 11: Left (A): Economy-wide human labor share drops steeply across both waves, pulling total legacy tax revenue (labor + capital) down from 25.4% to 18.2% of GDP in OECD. Right (B): Legacy tax codes suffer persistent fiscal deficits (-4.8% GDP peak), while modernizing taxation toward capital, compute, and land rents flips budgets into structural surplus (+9.7% to +12.3% GDP) capable of funding UBI/UBE.*

Because modern OECD welfare states collect roughly two-thirds of their revenue from payroll and wage taxation, **fiscal insolvency arrives in Wave 1 (2029–2031)—a full decade before robotic abundance matures**. Even as real GDP grows dramatically, the *taxed* labor base shrinks as a share of GDP while healthcare, public safety, and automatic unemployment stabilizers surge.

Crucially, this fiscal crisis is **purely institutional, not physical**: the aggregate economic pie is growing rapidly. Shifting tax incidence onto automated capital, compute energy, and inelastic positional land rents turns a `-4.77%` of GDP deficit into a **+9.71% of GDP** surplus by 2045 in OECD (and **+7.79% of GDP** in Developing economies, *conditional* on domestic sovereign capture of automated capital rents rather than offshore profit shifting—a core game-theoretic tension modeled in Module 4).

---

## 4. Fisher Debt-Deflation & Asset Balance-Sheet Bifurcation

![Fisher Debt-Deflation and Asset Repricing](figures/fig12_debt_deflation_and_assets.png)

*Figure 12: Left (A): Under Fixed Money Deflation or NGDP +5% targeting, falling nominal construction/material costs push an 80% LTV abundant-land OECD mortgage deeply underwater (562% and 192% peak LTV). Material CPI +2% targeting prevents debt deflation (0 underwater years). Right (B): Even under stable CPI, Prime Urban homeowner equity compounds to 26.9× real 2026 levels while a Renting Knowledge Worker's pre-redistribution market wage drops to 0.43×.*

| Economy | Monetary Regime | Peak Rural Mortgage LTV | Underwater Years (`LTV > 100%`) | Peak Real Debt Multiplier | Prime Urban Equity (2050) | Diversified Capital Wealth (2050) | Renting Worker Wage (2050) |
|---|---|---:|---:|---:|---:|---:|---:|
| **OECD** | `CPI_2pct_Target` | **80.0%** (2026) | **0 yrs** | 1.00× | **26.9×** | **11.45×** | **0.425×** |
| **OECD** | `NGDP_5pct_Target` | **192.2%** (2048) | **19 yrs** | 2.13× | **25.1×** | **11.45×** | **0.425×** |
| **OECD** | `Fixed_Money_Deflation` | **562.2%** (2048) | **25 yrs** | 6.25× | **19.2×** | **11.45×** | **0.425×** |
| **Developing** | `CPI_2pct_Target` | **80.0%** (2026) | **0 yrs** | 1.00× | **7.7×** | **2.76×** | **0.589×** |
| **Developing** | `NGDP_5pct_Target` | **80.0%** (2026) | **0 yrs** | 1.00× | **7.8×** | **2.76×** | **0.589×** |
| **Developing** | `Fixed_Money_Deflation` | **87.5%** (2035) | **0 yrs** | 2.66× | **6.0×** | **2.76×** | **0.589×** |

### Why Monetary Policy Matters—And Where Its Power Stops

1. **The Deflationary Mortgage Trap (Fixed-Contract Stress Bound & OECD vs. Developing Asymmetry):** Two distinct forces hit abundant-land OECD homes simultaneously: (a) **real structural obsolescence** as autonomous robots cut replacement construction cost by `-69.2%` (Module 1 `shelter.py`), and (b) **nominal debt deflation** if the central bank allows nominal prices to fall (`Fixed_Money_Deflation` or `NGDP_5pct_Target` during a `>5%/yr` ASI boom). Holding the initial 30-year `5.5%` fixed mortgage contract without refinancing or non-recourse default (a deliberate stress bound), nominal home values drop far below remaining principal (`192%–562%` LTV; in real markets, homeowners would default or refinance earlier, transferring the loss onto mortgage lenders and banks). In Developing economies—where local construction labor is already inexpensive so robotic prefab reduces structure cost by only `-32.1%`—even `Fixed_Money_Deflation` peaks at `87.5%` LTV (`0` underwater years).
2. **Material CPI Targeting Solves Banking Collapse—With a Headline-Inflation Trade-Off:** Expanding the nominal money supply to hold the *Material* CPI at `+2%/yr` completely eliminates deflationary mortgage defaults (`0` underwater years globally). Note the real-world monetary trade-off: because prime urban land inflates `7–10×` in real terms, holding *Material* CPI at `+2%/yr` implies noticeably higher *headline* CPI (via urban shelter rents), creating political tension for central banks. Nor does monetary policy prevent extreme balance-sheet bifurcation: Prime Urban real estate delivers **26.9×** real net equity by 2050 in OECD (**7.7×** in Developing), Diversified Capital delivers **11.45×** (**2.76×** in Developing), while a **Renting Knowledge Worker's** market wage shrinks to **0.425×** (`0.589×` Developing) absent redistribution. The decisive divide of the 2030s–2040s is **pre-transition ownership of positional land and productive equity**.

---

## 5. Global Demographics to 2101: Four 21st-Century Attractors

![Four Global Demographic Attractors to 2101](figures/fig13_global_demographics.png)

*Figure 13: Left (A): Exact 21-cohort Leslie projections from 8.20B (2026) diverge by 5.46 billion humans by 2101 across four post-singularity regimes. Right (B): Radical Longevity / LEV pushes global median age to 59.4 years (and OECD 65+ share to 60.6%), whereas Pro-Natalist Abundance stabilizes median age near 37.5.*

| Demographic Regime (2026–2101) | World Pop 2056 | World Pop 2101 | Peak World Pop (Year) | OECD 2101 | Dev ex-SSA 2101 | SSA 2101 | World Eff. TFR (2101) | Median Age (2101) | World 65+ (2101) | OECD 65+ (2101) |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| **`Baseline_AntiNatalist`** | 9.23B | **7.75B** | 9.27B (2061) | 0.78B | 4.58B | 2.40B | 1.56 | 48.6 yrs | 29.0% | **46.6%** |
| **`Abundance_Pronatalist`** | 10.35B | **13.22B** | 13.22B (2101) | 1.55B | 8.29B | 3.38B | 2.35 | 37.5 yrs | 18.9% | 25.9% |
| **`Radical_Longevity_LEV`** | 9.64B | **10.76B** | 10.95B (2091) | 1.21B | 6.44B | 3.11B | 1.60 | **59.4 yrs** | **44.0%** | **60.6%** |
| **`Cultural_Selection_TwoGroup`** | 9.38B | **9.09B** | 9.57B (2076) | 1.06B | 5.61B | 2.42B | **2.23** | 43.4 yrs | 24.8% | 34.7% |

### Four Structural Demographic Takeaways

1. **Demographic Momentum Delays Peak Population Until ~2061:** Even under steep post-singularity anti-natalism (`TFR 1.10–1.95`), young cohorts already alive in Developing economies and Sub-Saharan Africa carry world population from `8.20B` to **`9.27B` in 2061** before net global decline begins. By 2101, however, OECD falls by **43%** (`1.38B → 0.78B`), while SSA grows `84%` (`1.30B → 2.40B`).
2. **Longevity Escape Velocity (LEV) Creates a Gerontocratic Equilibrium:** If ASI medicine cuts age-specific mortality by `88%` around 2048 while fertility stays low, world population never collapses (`10.76B` in 2101)—but **60.6% of OECD residents and 44.0% of all humans are aged 65+**. In a world where biological aging is arrested and physical robots perform elder care, traditional pay-as-you-go pension ratios become obsolete, but **intergenerational wealth lock-in** intensifies: early pre-singularity asset holders never bequeath prime land or equity.
3. **Cultural Selection Reverses Fertility Decline by Late Century:** Even when `85%` of humanity moves to low regional fertility (`1.00` OECD / `1.10` Dev ex-SSA / `1.60` SSA), a `15%` pronatalist subculture (`TFR = 3.70`, `84%` intergenerational retention) compounds from `15.0%` in 2026 to **`32.7%` of humanity by 2101**, pulling global effective TFR back above replacement to **`2.23`** and keeping world population at **`9.09B`**. Over a 100–200 year horizon, evolutionary demography selects strongly for groups that resist synthetic companion substitution and value biological family formation.
4. **Thermodynamic Compatibility Check (Coupling to Module 1):** Even at the upper demographic bound (`Abundance_Pronatalist`: `13.22B` humans by 2101), Module 1's physical ceilings remain unbreached for basic material needs: automated open-field agriculture supports up to ≈15–20B people on existing cropland, and `13.22B` people consuming high post-abundance primary thermal power (≈15 Kilowatts Thermal (kW_th) per capita) require ≈198 Terawatts Thermal (TW_th)—well below Module 1's **≈630 TW_th** (`+1.0°C`) global waste-heat ceiling (though unconstrained high-compute Jevons expansion could still push against planetary thermal limits).

---

## 6. Limitations & Handoff to Module 4

- **Exogenous Policy Response:** Module 3 compares *Legacy Tax* vs. *Capital-Tax Reform* and *CPI* vs. *Fixed-Money* regimes as exogenous scenarios. It does **not** yet answer *whether political elites and frontier AI owners will actually agree to redistribute* once they no longer need human workers or human soldiers—or how states without frontier compute will negotiate with AI superpowers.
- **Omitted 2026–2038 CapEx Buildout Hiring Boom & LEV Fertility-Window Caveat:** Our labor transition model tracks task displacement and Chess-Economy reallocation cleanly, but does not model the temporary construction/engineering hiring surge needed to build power grids, fabs, datacenters, and robotics factories during 2026–2038 (which can partially cushion early Wave 1 unemployment before Wave 2 robotics automates construction itself). Similarly, our `Radical_Longevity_LEV` scenario arrests mortality while keeping the biological reproductive age window fixed (`15–49`); if longevity medicine also extends female reproductive spans past age 50, LEV could shift toward higher long-run fertility.
- **No Endogenous Migration or Conflict Feedbacks:** Rapid regional divergence (OECD shrinking and aging while SSA grows to `2.4–3.4B`, combined with Wave 2 physical unemployment spikes in Developing economies) creates powerful migration, trade-control, and geopolitical bargaining pressures.
- **Handoff to Module 4:** Module 4 ([Game Theory, Social Contracts & Geopolitics](module4-game-theory-geopolitics.md)) takes Module 3's transition window (especially the narrow 2026–2036 pre-automation leverage window) as the strategic playing field for domestic social-contract bargaining, lab-vs.-state capture games, and 3-bloc international compute/mineral geopolitics.

---

## Reproducibility

```bash
uv run python scripts/run_module3.py   # Regenerates results/module3/* and docs/figures/fig10–fig13
uv run pytest tests/test_module3.py -v # Verifies conservation, fiscal identity, Fisher LTV, and Leslie cohorts
```

Interactive standalone explorer: `results/module3/module3_explorer.html` (and integrated into Act III of the Living Research Atlas at `site/index.html`).
