# Module 2 Plan: Macroeconomic Production, Prices & Capital Concentration

- **Date:** 2026-12-31
- **Scope:** General-equilibrium macroeconomic modeling over the 20–30 year transition and early post-singularity horizon across **both** Organisation for Economic Co-operation and Development (OECD) and Developing economies (`D-001`, `D-002`, `D-007`). Consumes physical cost floors and sensitivity bands directly from Module 1 (`results/module1/summary.json`). See [glossary.md](../glossary.md) for all acronyms and economic terms.

---

## Core Research Questions

1. **Wages & Factor Shares:** When Artificial Intelligence (AI) cognitive costs fall 100×–100,000× and robotic physical labor falls to $0.18–$2.38/hr (Module 1), what happens to human wages and the labor share of Gross Domestic Product (GDP) across elasticities of substitution ($\sigma$)?
2. **Market Structure & Rent Capture:** Under **Singleton** (monopoly) vs. **Oligopoly** vs. **Commoditized / Multipolar AI**, who captures the surplus—frontier AI owners, compute/energy capital owners, or fixed positional-land owners?
3. **Price Bifurcation & the "Chess Economy":** As reproducible material goods deflate sharply while fixed positional goods (prime urban land, status) inflate, how large can the human-only "authenticity / chess economy" (sports, art, companionship, care, governance) grow—and does it lift median wages above subsistence?
4. **Global Asymmetry (OECD vs. Developing):** How differently do high-wage service economies (OECD) and labor-abundant developing economies experience automation, necessity deflation, and capital concentration?
5. **Pre- vs. Post-Redistribution Welfare:** How do **Laissez-Faire**, **Tax-Funded Universal Basic Income (UBI)**, **Universal Basic Equity (UBE)**, and **Neo-Feudal Patronage** compare on Gini inequality, Top 1% share, and median real welfare (both material and positional)?

---

## Theoretical & Mathematical Design (`src/ourfuture/module2/`)

### 1. `production.py` — Nested Constant Elasticity of Substitution (CES) Production
- **Inner Cognitive Nest ($C$):** Human cognitive labor ($L_c$) + AI compute ($K_c$), elastic substitution $\sigma_c \gt 1$ (baseline 2.5, swept over 1.5–5.0).
- **Inner Physical Nest ($F$):** Human physical labor ($L_p$) + Robotic capital ($K_p$), elastic substitution $\sigma_p \gt 1$ (baseline 2.0, swept over 1.2–4.0).
- **Outer Aggregate Nest ($Y_M$):** Cognitive ($C$), Physical ($F$), Energy/Materials ($E$), and Fixed Physical Land/Resources ($T$) combined with complementary elasticity $\sigma_{\text{out}} \lt 1$ (baseline 0.6, capturing Baumol's cost disease).
- **Equilibrium clearing:** Human labor $(L_c, L_p)$ and land $T$ are inelastically supplied (clearing via wages $w_c, w_p$ and land rent $r_T$), while AI compute, robots, and energy expand elastically at Module 1's cost floors (marked up by market power $\mu$).
- **Calibration:** Separate calibrated parameter sets for **OECD (Developed)** and **Developing (Global South)** representative economies.

### 2. `market_structure.py` — Singleton vs. Oligopoly vs. Commoditized AI
- Maps effective competitor count ($N_{\text{eff}}$) and strategic barriers into Lerner markups $\mu_c$ on frontier cognition and $\mu_p$ on robotics ecosystems:
  - `Commoditized` ($\mu_c = 1.10$, open weights + competitive inference)
  - `Oligopoly` ($\mu_c = 2.50$, 3–5 frontier labs / duopoly)
  - `Singleton` ($\mu_c = 10.0$, decisive monopoly / state-captured lab; also checks optimal limit-pricing below human wages)
- Quantifies the **Rent-Shifting Theorem**: commoditizing AI lowers monopoly rents $s_\pi$ to near zero and expands total output $Y_M$, while shifting surplus rents to scarce complements (land $s_T$, capital $s_K$, energy $s_E$).

### 3. `bifurcation.py` — Price Bifurcation & the "Chess Economy"
- Three-sector household consumption model with non-homothetic Stone-Geary subsistence floor on reproducible Material goods ($M$), fixed-supply Positional goods ($P$), and human-only Authenticity / Chess-Economy services ($H$).
- Endogenously solves for:
  - Material price deflation ($P_M$) vs. Positional price inflation ($P_P$)
  - Equilibrium share of GDP and human employment absorbed by the Chess Economy ($s_H$, $w_H$)
  - Separate **Material Real Welfare** vs. **Composite (Material + Positional) Real Welfare** indices.

### 4. `distribution.py` — Wealth Tiers, Inequality & Redistribution Regimes
- Five wealth/income cohorts calibrated to World Inequality Database benchmarks (`Bottom 50%`, `Middle 40%`, `Next 9%`, `Top 0.9%`, `Top 0.1%`) for both OECD and Developing economies.
- Computes exact Lorenz curve, **Gini coefficient**, Top 1% income share, Bottom 50% subsistence coverage ratio (against Module 1's OECD-Standard and Developing-World baskets), and median welfare across:
  - `Laissez_Faire`
  - `Tax_UBI` (30% rent/capital tax distributed equally per capita)
  - `Universal_Basic_Equity` (30% citizen sovereign wealth stake in AI/robotic capital + land-value capture)
  - `Patronage_Low_Redist` (Singleton/Oligopoly + 5% transfer, relying on the Chess Economy)

### 5. `scenarios.py` & `plots.py` — Integrated Outputs & Visuals
- Exports `results/module2/summary.json`, `results/module2/scenario_table.csv`, interactive `results/module2/module2_explorer.html`, and 4–5 static charts in `docs/figures/`:
  - `fig6_factor_shares_and_wages.png`: Labor/Capital/Land/Monopoly income shares & wage collapse across Module 1 regimes (OECD vs. Developing) and $\sigma$ sensitivity.
  - `fig7_market_structure_rents.png`: Singleton vs. Oligopoly vs. Commoditized AI — output expansion and where rents accrue.
  - `fig8_price_bifurcation_and_chess_economy.png`: Material deflation vs. Positional inflation + Chess Economy wage/GDP sensitivity.
  - `fig9_inequality_and_redistribution.png`: Gini coefficient, Top 1% share, and Bottom 50% real welfare across Laissez-Faire, UBI, UBE, and Patronage (OECD vs. Developing).

---

## Verification Plan (`AGENTS.md` Compliance)
- `tests/test_module2.py`: Exact CES Euler adding-up / income-share sum = 1.0, comparative statics (monotonicity in $\sigma$, $\mu$, and automation costs), market-clearing residuals $\lt 10^{-8}$, Gini bounds in $[0, 1]$, OECD vs. Developing consistency, and plot smoke test.
- Visual inspection of all generated figures via `read_file`.
- Independent subagent review (scientific/economics rigor + Markdown/acronym audit) and `uv run python scripts/check_markdown.py` (0 GFM issues) before finalizing.
