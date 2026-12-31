# Module 3 Plan: Transition Dynamics & Demographics (2026–2056+ / 2100)

> **Status:** Active implementation plan (2026-12-31). Builds directly on Module 1 (`v1.2`) physical cost floors & cohort robotics Ordinary Differential Equation (ODE) and Module 2 (`v1.2`) nested Constant Elasticity of Substitution (CES) + 3-sector equilibrium.

---

## 1. Core Questions Module 3 Answers

Modules 1 and 2 mapped physical ceilings and comparative-statics equilibria. Real societies live through the **disequilibrium transition** between 2026 and 2056+ (and demographic waves out to 2100):

1. **The Messy Middle (`trajectories.py`, `labor_transition.py`):** When cognitive Artificial Superintelligence (ASI) scales on a 2–6 year software curve while dexterous robots follow a 5–15 year manufacturing cohort curve (Module 1), how large is the **frictional unemployment hump** during occupational reallocation into the Chess Economy? How badly do **payroll-tax-dependent budgets** break before tax systems shift to capital/land/Universal Basic Equity (UBE)?
2. **Debt Deflation & Asset Bifurcation (`debt_assets.py`):** When reproducible material costs drop 68% and robotic prefab cuts abundant-land structures 61% while prime urban land surges 7×, what happens to mortgaged exurban homeowners, renting knowledge workers, and prime urban owners under **2% Consumer Price Index (CPI) inflation targeting**, **Nominal Gross Domestic Product (NGDP) targeting**, vs. **fixed money supply (Fisher debt-deflation)**?
3. **Global Demographics to 2100 (`demographics.py`):** Using an exact 5-year age-structured **Leslie cohort matrix** initialized to 2026 United Nations World Population Prospects (WPP) baselines across Organisation for Economic Co-operation and Development (OECD), Developing (ex-Sub-Saharan Africa), and Sub-Saharan Africa (SSA), how do **anti-natalist synthetic substitution**, **pro-natalist material abundance**, **Radical Life Extension (RLE) / Longevity Escape Velocity (LEV)**, and **two-group cultural fertility selection** reshape total population, median age, and dependency ratios through 2100?

---

## 2. Module Architecture (`src/ourfuture/module3/`)

- `trajectories.py`: Annual `2026–2056` physical & automation shock generators coupling Module 1's logistic cohort robot fleet ODE to `Fast_ASI_Fast_Robots` (1.0 yr doubling + compact fusion), `Baseline_Messy_Middle` (1.5 yr doubling + abundant solar), and `Slow_Constrained_Rollout` (2.5 yr doubling), with explicit Developing-World hardware diffusion lag.
- `labor_transition.py`: Year-by-year dynamic coupling to Module 2's nested CES + 3-sector equilibrium with Mortensen-Pissarides occupational reallocation lag ($`\dot{h} = \gamma_{\text{realloc}}(h^* - h)`$), frictional unemployment trajectories (`u_cog`, `u_phys`, `u_total`), and fiscal scissors (legacy payroll/income tax revenue collapse vs. transfer outlay).
- `debt_assets.py`: Fisher debt-deflation & balance-sheet simulator comparing `CPI_2pct_Target`, `NGDP_5pct_Target`, and `Fixed_Money_Deflation` across four household archetypes (Prime Urban Owner, Abundant-Land Mortgaged Owner, Renting Knowledge Worker, Frontier Capital Holder).
- `demographics.py`: Exact 5-year age-structured Leslie cohort projection (`0–100+`, `2026–2101`) across OECD, Developing (ex-SSA), and SSA under four demographic regimes (`Baseline_AntiNatalist`, `Abundance_Pronatalist`, `Radical_Longevity_LEV`, `Cultural_Selection_TwoGroup`).
- `scenarios.py`: Orchestrator exporting `results/module3/summary.json` and `results/module3/transition_timeseries.csv`.
- `plots.py`: Publication-ready figures (`fig10`–`fig13`) + standalone interactive HyperText Markup Language (HTML) explorer.

---

## 3. Verification & Quality Gates

- Unit tests in `tests/test_module3.py` verifying:
  - Trajectory monotonicity & bounds (`2026` baseline identity, `0 <= u <= 1`, smooth cohort ODE convergence).
  - Exact fiscal accounting (`deficit == transfers + baseline_spend - revenue`) and Fisher real-debt identity (`real_debt_index == nominal_debt / price_level`).
  - Exact Leslie cohort conservation (`pop(t+5) == sum(survived_cohorts) + births_survived`, non-negativity, dependency ratio bounds, two-group cultural selection share convergence).
- Live GitHub Flavored Markdown (GFM) check (`scripts/check_markdown.py`) and independent subagent scientific/code/GFM review before moving to Module 4.
