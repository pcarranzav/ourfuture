# Module 4 Plan: Game Theory, Social Contracts & Geopolitics

> **Status:** Active implementation plan (2026-12-31). Builds directly on Module 1 (`v1.2`) physical subsistence floors (`$228/mo` Organisation for Economic Co-operation and Development (OECD) / `$94/mo` Developing under Abundant Solar), Module 2 (`v1.2`) capital concentration & 5 market structures (`Buyout Singleton` Gini `0.77–0.80`), and Module 3 (`v1.0`) 2026–2040 pre-automation leverage window.

---

## 1. Core Questions Module 4 Answers

Modules 1–3 established that post-singularity physics makes universal material abundance remarkably cheap—yet market equilibrium concentrates up to `55%` of income in frontier Artificial Superintelligence (ASI) owners and up to `65–77%` in fixed positional land while eroding legacy payroll tax bases. Module 4 asks the decisive **strategic and political-economy questions**:

1. **Domestic Social-Contract Bargaining (`domestic_bargaining.py`):** Once human labor share approaches zero and autonomous security reduces reliance on human soldiers, why would capital/ASI elites redistribute at all? Modeling a two-period **Acemoglu–Robinson / Bueno de Mesquita Selectorate bargaining game** across Period 1 (`2026–2036`, high pre-automation leverage) and Period 2 (`2040+`, low post-automation leverage), under what exact institutional commitment and coercion-cost thresholds does the **Subgame-Perfect Equilibrium (SPE)** land in:
   - **Pre-Committed Constitutional Universal Basic Equity (UBE)**,
   - **Fragile Annual Tax-funded Universal Basic Income (UBI)** (vulnerable to time-inconsistency reneging),
   - **Bread-and-Circuses Subsistence Patronage** (abundant cheap goods, zero political voice), or
   - **Neo-Feudal Coercion**?
2. **Frontier Artificial Intelligence (AI) Lab vs. Host State Capture (`state_capture.py`):** Does a frontier Singleton/Oligopoly AI lab "eat the state," get nationalized, or fuse with the state as a protected **National Champion**? How does **international ASI race pressure** ($\rho_{\text{race}}$) shift the Nash equilibrium between `Share_Equity_Comply`, `Regulatory_Capture_Lobby`, and `Offshore_Arbitrage` vs. `Constitutional_UBE_Tax`, `Nationalize_Command`, and `Protect_National_Champion`?
3. **3-Bloc International Diffusion & Strategic Trade (`geopolitics.py`):** How do nations without frontier compute pay for UBI/UBE—and will AI superpowers leave everyone else behind? Modeling **Frontier AI Superpowers** (`1.8B` people), **Resource & Energy-Rich States** (`1.9B` people), and **Labor-Abundant Developing Economies** (`4.5B` people) across **Open Commodity Diffusion**, **Mercantilist Compute/Robotics Export Controls**, and **Bipolar Tech-Bloc Competition**, we solve equilibrium material living standards (in Module 1 OECD and local baskets), mineral counter-embargo leverage, and geopolitical stability.

---

## 2. Module Architecture (`src/ourfuture/module4/`)

- `domestic_bargaining.py`: Exact backward-induction Subgame-Perfect Equilibrium (SPE) solver for the 2-period Elite vs. Citizen bargaining game, producing regime classification, equilibrium transfer share, citizen material welfare (in Module 1 baskets), elite payoff, and a full 2D phase diagram over `(institutional_commitment, autonomous_security_cost)` for both Organisation for Economic Co-operation and Development (OECD) and Developing economies.
- `state_capture.py`: Exact bimatrix pure-strategy Nash equilibrium and Stackelberg leadership solver for Frontier Lab vs. Host State across international race pressure $\rho_{\text{race}} \in [0, 1]$, showing the phase transition from Constitutional UBE Taxation to State-Fused National Champion capture.
- `geopolitics.py`: 3-Bloc strategic trade, mineral leverage, and diffusion equilibrium model comparing `Open_Commodity_Diffusion`, `Mercantilist_Export_Controls`, and `Bipolar_Tech_Bloc_Competition` with endogenous mineral retaliation and superpower patronage bidding.
- `scenarios.py`: Orchestrator exporting `results/module4/summary.json` and `results/module4/geopolitics_table.csv` (strict RFC 8259 JSON, `allow_nan=False`).
- `plots.py`: Publication-ready figures (`fig14`–`fig17`) + standalone interactive HTML explorer (`results/module4/module4_explorer.html`).

---

## 3. Verification & Quality Gates

- Unit tests in `tests/test_module4.py` verifying:
  - Exact SPE optimality (no profitable unilateral deviation by Elite or Citizens in Period 1 or Period 2) and monotonic phase boundaries as institutional commitment and security cost vary.
  - Exact Nash equilibrium best-response verification (`u_i(s_i^*, s_{-i}^*) >= u_i(s_i', s_{-i}^*)`) for the Lab-vs.-State game across all race-pressure levels.
  - Exact population conservation across the 3 global blocs (`1.8B + 1.9B + 4.5B == 8.2B`), positive welfare bounds, and monotonic welfare dominance (`Open_Commodity_Diffusion > Bipolar_Tech_Bloc_Competition > Mercantilist_Export_Controls` for Labor-Abundant Developing economies).
- Live GitHub Flavored Markdown (GFM) verification (`scripts/check_markdown.py`) and independent subagent scientific/code/GFM review.
