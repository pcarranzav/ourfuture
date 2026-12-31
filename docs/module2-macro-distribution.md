# Module 2: Macroeconomic Production, Prices & Capital Concentration — v1.0

> **Purpose:** Consuming Module 1's physical cost floors ([module1-physical-floors.md](module1-physical-floors.md)), we model how collapsing Artificial Intelligence (AI) and robotic automation costs reshape wages, factor income shares, monopoly vs. land rents, price bifurcation between necessities and positional goods, the human-authenticity ("chess") economy, and inequality—across **both** Organisation for Economic Co-operation and Development (OECD) and Developing economies.
>
> All parameters and assumptions are logged in [decisions-and-assumptions.md](decisions-and-assumptions.md) (`A-016`–`A-020`), every acronym and economic term is defined in [glossary.md](glossary.md), and all results are reproduced deterministically via `uv run python scripts/run_module2.py`.

---

## Executive Summary

| Macroeconomic Metric (Market Regime Explicitly Noted) | OECD 2026 | OECD Abundant Solar | OECD Fusion | Developing 2026 | Developing Abundant Solar | Developing Fusion |
|---|---:|---:|---:|---:|---:|---:|
| **Real Material Output ($Y_M$, Commoditized AI)** | 1.00× | 4.70× | 7.13× | 1.00× | 1.53× | 2.54× |
| **Material-Sector Human Labor Share (Commoditized AI)** | 65.3% | 11.1% | 4.4% | 64.5% | 49.3% | 31.3% |
| **Fixed Land & Scarce-Complement Share ($Y_M$, Commoditized AI)** | 18.0% | 50.5% | 66.7% | 19.0% | 25.3% | 35.3% |
| **Human Cognitive Wage ($w_c$, Commoditized AI, 2026 USD/hr)** | $55.00/hr | $22.25/hr | $11.37/hr | $10.00/hr | $4.49/hr | $2.71/hr |
| **Human Physical Wage ($w_p$, Commoditized AI, 2026 USD/hr)** | $28.00/hr | $38.29/hr | $24.54/hr | $4.00/hr | $5.75/hr | $6.36/hr |
| **Positional Price Inflation ($`P_P / P_M`$, Oligopoly 3-Sector)** | 1.00× | 4.09× | 7.40× | 1.00× | 1.47× | 2.53× |
| **3-Sector Human Labor Share (incl. Chess Economy, Oligopoly)** | 52.1% | 18.8% | 13.5% | 55.1% | 44.8% | 33.0% |
| **Pre-Tax Income Gini — Laissez-Faire (Oligopoly)** | 0.52 | 0.67 | 0.67 | 0.58 | 0.62 | 0.67 |
| **Income Gini — Universal Basic Equity (UBE, 35%, Oligopoly)** | 0.38 | 0.41 | 0.41 | 0.43 | 0.44 | 0.45 |
| **Bottom 50% Real Material Power (Laissez-Faire → UBE, Oligopoly)** | 2.03× → 3.32× OECD | 3.79× → 12.04× OECD | 6.00× → 21.43× OECD | 1.15× → 1.96× Local | 1.34× → 2.73× Local | 1.73× → 4.45× Local |

**Five headline findings for Modules 3 & 4:**

1. **The "Messy Middle" emerges endogenously from nested substitution:** In OECD `Constrained_Transition` (Commoditized AI), cognitive wages fall ($55.00 → $46.35/hr) while physical wages **surge +40%** ($28.00 → $39.06/hr) because AI expands output faster than early robots displace physical trades—before mature robotics pulls physical wages back down ($24.54/hr under Fusion) and drives Material-sector labor share to **4.4%**.
2. **The Rent-Shifting Theorem vs. "Eating the Economy" (Market Structure):** Under pure pricing markups, commoditizing AI ($\mu_c = 1.1\times$) expands OECD real output **2.5× more** than a flat-markup Singleton ($\mu_c = 10\times$: **4.70× vs. 1.87×**), shrinks monopoly rents from **21% → 3%**, and shifts surplus rents directly to **fixed land and scarce complements** (**50.5%** of Material income!). By contrast, a **vertically integrated Buyout Singleton** deploying internally near marginal cost ($\mu_c = 1.15\times$) restores **4.61×** abundance while absorbing productive capital and land onto its balance sheet (**52.5%** of Material income / **46.2%** of 3-sector GDP, pushing Laissez-Faire Gini to **0.75** and Top 1% share to **45.4%**)—whereas a flat-markup API Singleton chokes off 60% of abundance and makes aggregate households dramatically poorer ($22.5k vs. $40.9k Laissez-Faire; $51.1k vs. $134.6k under UBE).
3. **Price Bifurcation creates a Welfare Paradox:** As material abundance expands, surging wealth bids up fixed positional goods (prime urban/coastal land, status) by **4.09×–7.40×** relative to material goods in OECD economies. Under Laissez-Faire (`Abundant Solar`, Oligopoly), OECD Bottom 50% real *material* income rises **1.86×** ($17.2k → $32.1k/yr), yet **Stone-Geary Composite (Material + Positional)** purchasing power rises only **1.35×** ($17.2k → $23.3k/yr) because prime cities inflate out of reach.
4. **The "Chess Economy" absorbs displaced white-collar labor first and sets an endogenous wage floor:** With independent cognitive and physical migration into exclusively human services ($H$: live sports, authentic art, companionship, governance, luxury care), **84% of OECD cognitive workers** shift out of Material production in `Abundant Solar` (Oligopoly) while **84% of physical workers stay** in $M$. Under baseline authenticity preferences ($\beta_H = 0.12$), total OECD 3-sector human share stabilizes around **13.5–18.8% of Gross Domestic Product (GDP)**; if synthetic substitutes shrink $\beta_H$ to 0.03, total human share falls to **9.3%** (a narrow patronage economy).
5. **International Divergence widens sharply between OECD and Developing economies:** Because global hardware/robots cost far more relative to Developing-World wages ($10/$4/hr vs. $55/$28/hr), Developing economies automate slower (**1.53×–2.54×** output expansion vs. **4.70×–7.13×** in OECD). Even with domestic **UBE (35%)**, Developing Bottom 50% reaches **0.59×** of an OECD-standard material basket in `Abundant Solar` (2.73× local subsistence; 0.96× OECD under Fusion), vs. **12.04×** in OECD—setting up the core geopolitical tension of Module 4.

---

## 1. Nested Production, Factor Shares & Substitutability

![Factor Shares and Substitutability Sensitivity](figures/fig6_factor_shares_and_wages.png)

### Key Mechanics (`production.py`, `A-016`)

Reproducible material and cognitive output ($Y_M$) is modeled with a calibrated, Constant Returns to Scale (CRS) two-level nested Constant Elasticity of Substitution (CES) function expressed in **baseline-normalized quantity indices** ($\tilde{X} \equiv X / X_0 = 1$ in 2026, so primal and dual share parameters $\omega_c, \omega_p, \alpha_i$ coincide identically):

```math
\tilde{C} = \left[\omega_c \tilde{L}_c^{\frac{\sigma_c - 1}{\sigma_c}} + (1 - \omega_c) \tilde{K}_c^{\frac{\sigma_c - 1}{\sigma_c}}\right]^{\frac{\sigma_c}{\sigma_c - 1}}, \qquad
\tilde{F} = \left[\omega_p \tilde{L}_p^{\frac{\sigma_p - 1}{\sigma_p}} + (1 - \omega_p) \tilde{K}_p^{\frac{\sigma_p - 1}{\sigma_p}}\right]^{\frac{\sigma_p}{\sigma_p - 1}}
```

```math
\tilde{Y}_M = \left[\alpha_C \tilde{C}^{\frac{\sigma_{\text{out}} - 1}{\sigma_{\text{out}}}} + \alpha_F \tilde{F}^{\frac{\sigma_{\text{out}} - 1}{\sigma_{\text{out}}}} + \alpha_E \tilde{E}^{\frac{\sigma_{\text{out}} - 1}{\sigma_{\text{out}}}} + \alpha_T \tilde{T}^{\frac{\sigma_{\text{out}} - 1}{\sigma_{\text{out}}}}\right]^{\frac{\sigma_{\text{out}}}{\sigma_{\text{out}} - 1}}
```

- **Inner automation nests ($\sigma_c = 2.5$, $\sigma_p = 2.0$ baseline):** Human cognitive labor ($L_c$) and AI compute ($K_c$) are gross substitutes ($\sigma_c \gt 1$), as are human physical labor ($L_p$) and robotics ($K_p$, $\sigma_p \gt 1$).
- **Outer complementary nest ($\sigma_{\text{out}} = 0.6 \lt 1$):** Captures Baumol's cost disease—abundant tokens cannot substitute infinitely for physical energy ($E$) or fixed land/resources ($T$).
- **Exact general equilibrium:** Human endowments ($L_c, L_p$) and fixed land ($T$) clear via wages ($w_c, w_p$) and land rent ($r_T$), while compute, robots, and energy expand elastically at Module 1's physical cost floors times market markup ($\mu$). Euler's theorem holds identically to `< 10⁻¹¹`.
- **Sensitivity to substitutability ($\sigma_c$, Panel B, Commoditized AI):**
  - Under **gross complements** ($\sigma_c = 0.7, \sigma_p = 0.7$), OECD real cognitive wages **rise +23%** ($67.40/hr) and human labor share *rises* to **69.7%** (classic AI-as-pure-tool world).
  - Under **weak gross substitutes** ($\sigma_c = 1.3, \sigma_p = 1.2$), the output-scale effect still lifts cognitive wages (+20%, $66.30/hr) even as labor's share dips to **54.9%**.
  - Once $\sigma_c \ge 2.5$ (true task-level automation), substitution decisively beats the scale effect: OECD Material-sector labor share drops from **11.1%** ($\sigma_c = 2.5$) to **3.9%** ($\sigma_c = 3.5$) and **2.2%** ($\sigma_c = 5.0$), with cognitive wages crashing to **$6.07/hr** (11% of 2026).
- **OECD vs. Developing asymmetry:** Because baseline Developing wages ($10/$4/hr) are 5.5×–7× lower than OECD wages ($55/$28/hr), the exact same global robots ($2.79/hr in transition, $0.68/hr in Solar) penetrate Developing physical labor much later. Developing physical wages rise gently ($4.00 → $5.75 → $6.36/hr) while cognitive Business Process Outsourcing (BPO) / white-collar wages drop ($10.00 → $4.49 → $2.71/hr).

---

## 2. Market Structure: Singleton vs. Oligopoly vs. Commoditized AI

![Market Structure and Rent Shifting](figures/fig7_market_structure_rents.png)

### The Rent-Shifting Theorem vs. Vertical Buyout ("Eating the Economy") (`market_structure.py`, `A-017`)

Upstream market power operates through **two distinct channels**: (1) **Application Programming Interface (API) markups** ($\mu_c, \mu_p$) charged to external buyers, and (2) **vertical integration & balance-sheet buyout**, where frontier principals deploy Artificial Superintelligence (ASI) internally near marginal cost (eliminating flat-markup deadweight loss) while outcompeting incumbents and absorbing productive capital ($\alpha_{\text{cap}}$) and commercial/scarce land ($\alpha_{\text{land}}$) onto their own balance sheets. Comparing all five regimes in `Abundant_Solar_No_Fusion`:

| Market Structure (`Abundant Solar`) | $\mu_c$ / $\mu_p$ (Buyout $`\alpha_{\text{cap}}/\alpha_{\text{land}}`$) | OECD $Y_M$ | Frontier Balance Sheet | External Land Rent | OECD Laissez-Faire Gini (Top 1%) | Developing $Y_M$ (Gini) |
|---|---:|---:|---:|---:|---:|---:|
| **Commoditized / Open-Weight** (15+ rivals) | 1.10× / 1.15× (0% / 0%) | **4.70×** | 3.3% | **50.5%** | 0.66 (24.6%) | **1.53×** (0.64) |
| **API Oligopoly** (3–5 Labs, pricing only) | 2.50× / 1.50× (0% / 0%) | 3.63× | 15.7% | 42.5% | 0.67 (28.2%) | 1.36× (0.62) |
| **Vertical Oligopoly** (3–5 Hyperscale Conglomerates) | 1.35× / 1.25× (45% / 20%) | **4.42×** | **31.3%** | 38.8% | **0.71** (35.5%) | 1.48× (0.66) |
| **API Singleton** (Flat 10× markup, no buyout) | 10.0× / 3.00× (0% / 0%) | 1.87× | 21.0% | 27.3% | 0.61 (26.1%) | 1.14× (0.58) |
| **Buyout Singleton** ("Eats the Economy") | 1.15× / 1.20× (75% / 45%) | **4.61×** | **52.5%** | 27.4% | **0.75** (**45.4%**) | **1.51×** (**0.69**) |

- **Rent-Shifting under Commoditized Open-Weight AI:** Commoditizing ASI does **not** eliminate rent concentration—it prevents any single AI lab from eating the economy (`0%` lab buyout) and shifts rents straight onto broad owners of **fixed land, prime geography, energy, and compute Capital Expenditure (CapEx)** (50.5% fixed land + 35.1% capital/energy).
- **Two Completely Different Singletons:**
  - A **pure API-markup Singleton** (`10×`) hits classic monopoly deadweight loss—choking OECD real output from **4.70× down to 1.87×** (−60%), capturing only **21.0%** of Material income, and making aggregate households dramatically poorer.
  - A **Vertically Integrated / Buyout Singleton** deploys ASI internally near marginal cost (`1.15×`), restoring **4.61×** abundance while buying up or equity-swapping productive capital (75%) and scarce land/assets (45%) onto its balance sheet. Frontier-owner capture jumps to **52.5% of Material GDP**, driving OECD **Top 1% income share to 45.4%** and **Laissez-Faire Gini to 0.75** (`0.69` / `42.1%` Top 1% in Developing)!
- **Vertical Oligopoly (3–5 Conglomerates):** Sits in the middle (`4.42×` output, `31.3%` conglomerate capture, `0.71` Gini): rival conglomerates deploy internally near cost, yet competition between them limits total takeover and bids up external land rents (`38.8%`).
- **Scope note & handoff to Modules 3 & 4:** Above, `Frontier Balance Sheet` and `External Land Rent` measure shares of 1-sector Material income ($Y_M$), whereas `Gini` and `Top 1%` are evaluated on the full 3-sector equilibrium (where $\alpha_{\text{land}}$ also absorbs 45% of Positional goods $P$, putting **46.2%** of 3-sector OECD GDP on the Buyout Singleton balance sheet). Even under a Buyout Singleton, a pre-committed 35% **Universal Basic Equity (UBE)** stake pulls Gini from **0.75 → 0.47** (vs. **0.41** under Commoditized AI) while keeping **4.61×** abundance—making the *dynamic accumulation path* (Module 3) and *state-capture / nationalization bargaining game* (Module 4) decisive.
- **Coase's One-Person Firm corollary:** Under Commoditized AI, pure cognitive margins collapse toward zero; durable corporate profits accrue only to firms holding **physical infrastructure, network effects, proprietary real-world data, regulatory licenses, or positional assets**.

---

## 3. Price Bifurcation & the "Chess Economy"

![Price Bifurcation and the Chess Economy](figures/fig8_price_bifurcation_and_chess_economy.png)

### Three-Sector Equilibrium (`bifurcation.py`, `A-018`)

Extending the Material sector ($M$) into a Walras-consistent three-sector economy with Stone-Geary preferences above exact M-unit subsistence ($\bar{m} = 0.221$ OECD / $0.295$ Developing, calibrated to Module 1's annual baskets):

```math
I = Y_M + P_P Q_P + P_H Y_H, \qquad P_P Q_P = \frac{\beta_P}{\beta_M}(Y_M - \bar{m}), \qquad P_H Y_H = \frac{\beta_H}{\beta_M}(Y_M - \bar{m})
```

- **Bifurcation of living costs (Panel A, Oligopoly):** Relative to 2026 (= 1.00× identically), real material unit costs (`1 / Y_M`) fall to **0.29×** in `Abundant Solar` and **0.17×** in `Fusion`, while fixed-supply **Positional Goods ($`P_P / P_M`$)** surge **4.09×** (Solar) to **7.40×** (Fusion) in OECD economies (and **1.47× → 2.53×** in Developing economies).
- **Independent skill migration & the Chess Economy wage floor (Panel B, `Abundant Solar`, Commoditized AI):** Holding total 2026 baseline workforce hours strictly fixed, cognitive and physical workers independently migrate into exclusively human services ($H$) until skill-relative wages equilibrate (interior equilibrium holds cleanly with `cap=False` across all baseline and sweep scenarios!):
  - **Asymmetric migration:** In OECD `Abundant Solar` (Oligopoly), **84% of cognitive workers** migrate out of Material production into $H$, while **84% of physical workers stay** in $M$ (shifting to $H$ only once Fusion robotics saturates, when Chess workforce reaches **83.4%**).
  - **Narrow Authenticity ($\beta_H = 0.03$, synthetic entertainment/companions dominate):** Total OECD 3-sector human labor share drops to **9.3% of GDP**, with Chess wages at ≈$28.9/hr in material terms.
  - **Baseline Authenticity ($\beta_H = 0.12$):** Total OECD human share stabilizes at **16.1% of GDP** (Commoditized) to **18.8%** (Oligopoly), lifting the real material wage in $H$ to **$57.3–$65.2/hr** (and **$69.3/hr** under Fusion).
  - **Human-Centric Economy ($\beta_H = 0.30$):** Total OECD human share rebounds to **31.5% of GDP** (Developing: **52.8%**), with material-equivalent wages reaching **$141.0/hr**—yet positional prices ($P_P$) rise alongside total wealth, so labor never catches up to prime-asset owners without equity ownership or redistribution.

---

## 4. Inequality, Redistribution & Global Divergence

![Inequality and Redistribution Regimes](figures/fig9_inequality_and_redistribution.png)

### Five-Tier Distribution Outcomes (`distribution.py`, `A-019`–`A-020`)

Calibrating five household cohorts (`Bottom 50%`, `Middle 40%`, `Next 9%`, `Top 0.9%`, `Top 0.1%`) to World Inequality Database (WID) wealth shares (Bottom 50% holds 1–2% of financial capital and 4–5% of positional real estate; Top 1% holds 36–48% of financial capital and 75–85% of frontier monopoly equity). Note that 2026 Baseline Gini (`0.52` OECD, `0.58` Developing) measures **pre-tax market income** (between-cohort lower bound across 5 tiers, compared with ≈0.31–0.38 post-tax disposable Gini in OECD today). Composite welfare uses the exact **Stone-Geary Cost-of-Living Index (COLI)**—deflating only discretionary spending above local subsistence by positional/service price inflation while keeping subsistence at $P_M = 1$:

| Regime (`Abundant Solar`, Oligopoly) | OECD Gini | OECD Top 1% | OECD Bottom 50% Material (Stone-Geary Composite) | OECD Public Dividend | Developing Gini | Developing Bottom 50% Material (Local / OECD Baskets) |
|---|---:|---:|---:|---:|---:|---:|
| **2026 Baseline (Laissez-Faire, pre-tax)** | 0.52 | 16.2% | $17,240 ($17,240) | $0 | 0.58 | $2,118 (1.15× Local / 0.25× OECD) |
| **Laissez-Faire** (zero transfer) | **0.67** | **28.2%** | $32,121 ($23,295) | $0 | **0.62** | $2,461 (1.34× Local / 0.29× OECD) |
| **Patronage** (5–8% rent tax) | 0.63 | 26.7% | $41,111 ($28,928) | $9,665 | 0.60 | $2,782 (1.52× Local / 0.33× OECD) |
| **Tax-Funded Universal Basic Income (UBI)** (30% cap/land, 45% monop.) | 0.47 | 19.3% | $85,309 ($56,623) | $57,234 | 0.48 | $4,367 (2.38× Local / 0.51× OECD) |
| **Universal Basic Equity (UBE)** (35% citizen stake + 10–20% tax) | **0.41** | **17.1%** | **$102,128 ($67,162)** | **$75,568** | **0.44** | **$5,013 (2.73× Local / 0.59× OECD)** |

- **Why UBE outperforms Tax-Funded UBI structurally (preview of Module 4):** Both compress the Gini well below 2026 pre-tax levels (0.41–0.47) and lift OECD Bottom 50% real purchasing power **4.9×–5.9× in Material terms** (**3.3×–3.9× in Stone-Geary Composite terms**). The strategic difference explored in Module 4 is *political durability*: tax-funded UBI depends on annual legislative coalitions *after* labor loses bargaining power, whereas pre-committed citizen equity (UBE) anchors property rights in the productive capital stock.
- **Why Domestic Redistribution Alone Doesn't Solve Global Divergence:** Look at Panel B of Figure 9. Even with an ambitious 35% domestic UBE, Developing Bottom 50% real material income reaches **$5,013/yr** (**2.73×** local subsistence, **0.59×** of an OECD-standard material life—rising to **0.96×** under Fusion), while OECD Bottom 50% reaches **$102,128/yr** (**12.04×** OECD baskets)! Closing the international chasm depends on **open capital-goods diffusion, trade, and cross-border access to compute/robotics** (Module 4).

---

## Limitations & Handoff to Modules 3 & 4

Module 2 is a **comparative-statics general equilibrium** model; it intentionally leaves two critical dynamics for the next modules:

1. **Module 3 (Transition Dynamics & Demographics):** How do debt deflation, unemployment spikes during the 5–15 year cognitive-vs.-physical automation gap, robotic factory buildout lags, and demographic/longevity shifts unfold year-by-year from 2026 to 2056+?
2. **Module 4 (Game Theory, Social Contracts & Geopolitics):** If capital owners no longer need human workers or soldiers, under what strategic conditions are UBI or UBE *incentive-compatible* domestically—and do Frontier AI nations export cheap robots/open weights to Developing nations (**Open Diffusion**) or lock them out (**Mercantilist Export Controls**)?

---

*Interactive exploration:* Download or clone the repo and open [results/module2/module2_explorer.html](../results/module2/module2_explorer.html) locally in a browser (GitHub displays raw HTML source for `.html` files), or inspect raw outputs in [results/module2/summary.json](../results/module2/summary.json) and [results/module2/distribution_table.csv](../results/module2/distribution_table.csv).
