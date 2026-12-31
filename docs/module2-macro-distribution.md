# Module 2: Macroeconomic Production, Prices & Capital Concentration — v1.2

> **Purpose:** Consuming Module 1's physical cost floors ([module1-physical-floors.md](module1-physical-floors.md)), we model how collapsing Artificial Intelligence (AI) and robotic automation costs—under a **near-perfect Artificial Superintelligence (ASI) substitutability baseline** ($\sigma_c = 5.0$, $\sigma_p = 3.5$, swept to the exact linear $\sigma = \infty$ limit)—reshape wages, factor income shares, monopoly vs. buyout vs. land rents, price bifurcation between necessities and positional goods, the human-authenticity ("chess") economy, and inequality across **both** Organisation for Economic Co-operation and Development (OECD) and Developing economies.
>
> All parameters and assumptions are logged in [decisions-and-assumptions.md](decisions-and-assumptions.md) (`A-016`–`A-020`), every acronym and economic term is defined in [glossary.md](glossary.md), and all results are reproduced deterministically via `uv run python scripts/run_module2.py`.

---

## Executive Summary

| Macroeconomic Metric (Market Regime Explicitly Noted; ASI Baseline $`\sigma_c = 5.0, \sigma_p = 3.5`$) | OECD 2026 | OECD Abundant Solar | OECD Fusion | Developing 2026 | Developing Abundant Solar | Developing Fusion |
|---|---:|---:|---:|---:|---:|---:|
| **Real Material Output ($Y_M$, Commoditized AI)** | 1.00× | 6.78× | 8.83× | 1.00× | 3.19× | 5.55× |
| **Material-Sector Human Labor Share (Commoditized AI)** | 65.3% | 2.2% | 0.7% | 64.5% | 15.0% | 4.3% |
| **Fixed Land & Scarce-Complement Share ($Y_M$, Commoditized AI)** | 18.0% | 64.5% | 76.9% | 19.0% | 41.2% | 59.5% |
| **Human Cognitive Wage ($w_c$, Commoditized AI, 2026 USD/hr)** | $55.00/hr | $6.07/hr | $2.30/hr | $10.00/hr | $1.60/hr | $0.65/hr |
| **Human Physical Wage ($w_p$, Commoditized AI, 2026 USD/hr)** | $28.00/hr | $10.97/hr | $4.76/hr | $4.00/hr | $3.84/hr | $1.94/hr |
| **Positional Price Inflation ($`P_P / P_M`$, Oligopoly 3-Sector)** | 1.00× | 7.06× | 10.11× | 1.00× | 3.05× | 6.42× |
| **3-Sector Human Labor Share (incl. Chess Economy, Oligopoly)** | 52.1% | 12.1% | 11.9% | 55.1% | 21.7% | 10.6% |
| **Pre-Tax Income Gini — Laissez-Faire (Oligopoly)** | 0.52 | 0.68 | 0.67 | 0.58 | 0.72 | 0.76 |
| **Income Gini — Universal Basic Equity (UBE, 35%, Oligopoly)** | 0.38 | 0.41 | 0.41 | 0.43 | 0.46 | 0.46 |
| **Bottom 50% Real Material Power (Laissez-Faire → UBE, Oligopoly)** | 2.03× → 3.32× OECD | 5.43× → 20.43× OECD | 8.07× → 29.14× OECD | 1.15× → 1.96× Local | 1.55× → 5.34× Local | 2.30× → 10.92× Local |

**Five headline findings for Modules 3 & 4:**

1. **Under true ASI substitutability ($\sigma_c = 5.0, \sigma_p = 3.5$), Material human labor collapses toward zero:** In OECD `Constrained_Transition` (Commoditized AI), cognitive wages drop **−56%** ($55.00 → $24.26/hr) while physical wages fall only −11% ($24.85/hr); in Developing `Constrained_Transition`, physical wages actually **rise +22%** ($4.00 → $4.88/hr) while cognitive wages fall −46% ($5.40/hr). By `Abundant Solar` and `Fusion`, Material-sector human labor shrinks to **2.2% → 0.7%** in OECD (**15.0% → 4.3%** in Developing)—and at the exact **$\sigma = \infty$ linear limit**, hits **0.35%** in OECD and **1.45%** in Developing (`0.02%–0.09%` of 3-sector GDP!).
2. **The Rent-Shifting Theorem vs. "Eating the Economy" (Market Structure):** Under pure pricing markups, commoditizing AI ($\mu_c = 1.1\times$) expands OECD real output **2× more** than a flat-markup Singleton ($\mu_c = 10\times$: **6.78× vs. 3.41×**), shrinks monopoly rents from **31.0% → 2.8%**, and shifts surplus rents directly to **fixed land and scarce complements** (**64.5%** of Material income!). By contrast, a **vertically integrated Buyout Singleton** deploying internally near marginal cost ($\mu_c = 1.15\times$) restores **6.71×** abundance while absorbing productive capital and land onto its balance sheet (**55.0%** of Material income, pushing Laissez-Faire Gini to **0.77** and Top 1% share to **46.1%** in OECD, and **0.80 / 55.6%** in Developing).
3. **Price Bifurcation creates a sharp Welfare Paradox:** As material abundance expands 6×–9×, surging wealth bids up fixed positional goods (prime urban/coastal land, status) by **7.06×–10.11×** relative to material goods in OECD economies (`3.05×–6.42×` in Developing). Under Laissez-Faire (`Abundant Solar`, Oligopoly), OECD Bottom 50% real *material* income rises **2.67×** ($17.2k → $46.1k/yr), yet **Stone-Geary Composite (Material + Positional)** purchasing power rises only **1.65×** ($17.2k → $28.4k/yr) because prime cities inflate out of reach.
4. **The "Chess Economy" becomes virtually the entire human labor market:** Because ASI collapses Material human share to **0.4% → 0.1% of 3-sector GDP** in OECD (`Abundant Solar` / `Fusion`, Oligopoly), **92%** of the OECD workforce (`88%` in Developing under Fusion) migrates into exclusively human services ($H$: live sports, authentic art, companionship, governance, luxury care). Under baseline authenticity preferences ($\beta_H = 0.12$), total OECD 3-sector human share stabilizes at **12.0% of Gross Domestic Product (GDP)** ($71.0/hr); if synthetic substitutes shrink $\beta_H$ to 0.03, total human share collapses to **3.6%** ($19.3/hr).
5. **International Divergence widens sharply—yet UBE lifts Developing households past 1× OECD material baskets:** Under Laissez-Faire (`Abundant Solar`, Oligopoly), Developing Gini spikes from **0.58 → 0.72** (**0.76** under Fusion) while Bottom 50% stays stuck at **0.33× OECD baskets** (`1.55×` local subsistence). With domestic **UBE (35%)**, Developing Bottom 50% crosses **1.16× OECD baskets** (`5.34×` local, rising to **2.36× OECD** under Fusion)—while OECD Bottom 50% reaches **20.43× OECD baskets**, leaving a massive ~18× international chasm that sets up Module 4's geopolitical diffusion game.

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

- **Inner automation nests ($\sigma_c = 5.0$, $\sigma_p = 3.5$ true-ASI baseline):** Human cognitive labor ($L_c$) and ASI compute ($K_c$) are near-perfect substitutes, as are human physical labor ($L_p$) and dexterous robotics ($K_p$). We also solve the **exact linear perfect-substitute limit ($\sigma = \infty$)** analytically ($C = L + K$, where machines pin human Material wages at marginal machine cost $w \le p_k$ with `< 10⁻¹³` Euler precision).
- **Outer complementary nest ($\sigma_{\text{out}} = 0.6 \lt 1$):** Captures Baumol's cost disease—abundant tokens cannot substitute infinitely for physical energy ($E$) or fixed land/resources ($T$).
- **Exact general equilibrium:** Human endowments ($L_c, L_p$) and fixed land ($T$) clear via wages ($w_c, w_p$) and land rent ($r_T$), while compute, robots, and energy expand elastically at Module 1's physical cost floors times market markup ($\mu$). Euler's theorem holds identically to `< 10⁻¹¹`.
- **Sensitivity to substitutability ($\sigma_c$, Panel B, Commoditized AI):**
  - Under **gross complements** ($\sigma_c = 0.7, \sigma_p = 0.7$), OECD real cognitive wages **rise +23%** ($67.40/hr) and human labor share *rises* to **69.7%** (classic AI-as-pure-tool world).
  - Under **narrow-AI strong substitutes** ($\sigma_c = 2.5, \sigma_p = 2.0$), OECD Material labor falls to **11.1%** while Developing physical labor still holds **44.1%**.
  - At our **true-ASI baseline** ($\sigma_c = 5.0, \sigma_p = 3.5$), OECD Material labor collapses to **2.2%** (cognitive wage **$6.07/hr**, physical **$10.97/hr**) and Developing Material labor drops to **15.0%**.
  - At the **exact linear perfect-substitute limit ($\sigma = \infty$)**, machines pin Material wages directly at marginal deployment cost ($1.57/hr cognitive / $1.78/hr physical in OECD; $0.41/$0.64/hr in Developing), crushing Material human labor share to **0.35% in OECD** and **1.45% in Developing** (with Fixed Land climbing to **71.9%** and **60.3%**!).
- **OECD vs. Developing asymmetry:** Because baseline Developing wages ($10/$4/hr) are 5.5×–7× lower than OECD wages ($55/$28/hr), the same global robots penetrate Developing physical labor later—giving Developing economies an endogenous physical-wage bump in `Constrained Transition` ($4.00 → $4.88/hr) even while cognitive Business Process Outsourcing (BPO) / white-collar wages drop ($10.00 → $5.40 → $1.60 → $0.65/hr).

---

## 2. Market Structure: Singleton vs. Oligopoly vs. Commoditized AI

![Market Structure and Rent Shifting](figures/fig7_market_structure_rents.png)

### The Rent-Shifting Theorem vs. Vertical Buyout ("Eating the Economy") (`market_structure.py`, `A-017`)

Upstream market power operates through **two distinct channels**: (1) **Application Programming Interface (API) markups** ($\mu_c, \mu_p$) charged to external buyers, and (2) **vertical integration & balance-sheet buyout**, where frontier principals deploy Artificial Superintelligence (ASI) internally near marginal cost (eliminating flat-markup deadweight loss) while outcompeting incumbents and absorbing productive capital ($\alpha_{\text{cap}}$) and commercial/scarce land ($\alpha_{\text{land}}$) onto their own balance sheets. Comparing all five regimes in `Abundant_Solar_No_Fusion`:

| Market Structure (`Abundant Solar`, ASI Baseline $`\sigma_c=5.0/\sigma_p=3.5`$) | $\mu_c$ / $\mu_p$ (Buyout $`\alpha_{\text{cap}}/\alpha_{\text{land}}`$) | OECD $Y_M$ | Frontier Balance Sheet | External Land Rent | OECD Laissez-Faire Gini (Top 1%) | Developing $Y_M$ (Gini) |
|---|---:|---:|---:|---:|---:|---:|
| **Commoditized / Open-Weight** (15+ rivals) | 1.10× / 1.15× (0% / 0%) | **6.78×** | 2.8% | **64.5%** | 0.67 (24.4%) | **3.19×** (0.73) |
| **API Oligopoly** (3–5 Labs, pricing only) | 2.50× / 1.50× (0% / 0%) | 5.78× | 14.4% | 58.0% | 0.68 (27.9%) | 2.53× (0.72) |
| **Vertical Oligopoly** (3–5 Hyperscale Conglomerates) | 1.35× / 1.25× (45% / 20%) | **6.54×** | **31.5%** | 50.3% | **0.72** (35.5%) | 3.00× (0.77) |
| **API Singleton** (Flat 10× markup, no buyout) | 10.0× / 3.00× (0% / 0%) | 3.41× | 31.0% | 40.8% | 0.71 (34.2%) | 1.39× (0.65) |
| **Buyout Singleton** ("Eats the Economy") | 1.15× / 1.20× (75% / 45%) | **6.71×** | **55.0%** | 35.2% | **0.77** (**46.1%**) | **3.11×** (**0.80**) |

- **Rent-Shifting under Commoditized Open-Weight AI:** Commoditizing ASI does **not** eliminate rent concentration—it prevents any single AI lab from eating the economy (`0%` lab buyout) and shifts rents straight onto broad owners of **fixed land, prime geography, energy, and compute Capital Expenditure (CapEx)** (64.5% fixed land + 30.6% capital/energy, climbing to 71.9% land at $\sigma = \infty$!).
- **Two Completely Different Singletons:**
  - A **pure API-markup Singleton** (`10×`) hits classic monopoly deadweight loss—choking OECD real output from **6.78× down to 3.41×** (−50%), capturing **31.0%** of Material income, and making aggregate households dramatically poorer.
  - A **Vertically Integrated / Buyout Singleton** deploys ASI internally near marginal cost (`1.15×`), restoring **6.71×** abundance while buying up or equity-swapping productive capital (75%) and scarce land/assets (45%) onto its balance sheet. Frontier-owner capture jumps to **55.0% of Material income**, driving OECD **Top 1% income share to 46.1%** and **Laissez-Faire Gini to 0.77** (**0.80 / 55.6% Top 1%** in Developing)!
- **Vertical Oligopoly (3–5 Conglomerates):** Sits in the middle (`6.54×` output, `31.5%` conglomerate capture, `0.72` Gini): rival conglomerates deploy internally near cost, yet competition between them limits total takeover and bids up external land rents (`50.3%`).
- **Scope note & handoff to Modules 3 & 4:** Above, `Frontier Balance Sheet` and `External Land Rent` measure shares of 1-sector Material income ($Y_M$), whereas `Gini` and `Top 1%` are evaluated on the full 3-sector equilibrium (where $\alpha_{\text{land}}$ also absorbs 45% of Positional goods $P$). Note two important modeling boundaries: (1) our fixed-land parameter ($T = 1$) reflects irreducible prime geography plus current zoning caps—aggressive vertical upzoning (higher Floor Area Ratio (FAR)), rapid transit, and post-work remote relocation would partially soften positional land inflation; and (2) the Buyout Singleton's `75%` capital / `45%` land capture is an **exogenous scenario assumption** bounding unchecked vertical concentration rather than an endogenous Mergers and Acquisitions (M&A) equilibrium (in reality, antitrust, sovereign pushback, and financing constraints contest buyouts). Even under a Buyout Singleton, a pre-committed 35% **Universal Basic Equity (UBE)** stake pulls OECD Gini from **0.77 → 0.47** (vs. **0.41** under Commoditized AI) while keeping **6.71×** abundance—making the *dynamic accumulation path* (Module 3) and *state-capture / nationalization bargaining game* (Module 4) decisive.
- **Coase's One-Person Firm corollary:** Under Commoditized AI, pure cognitive margins collapse toward zero; durable corporate profits accrue only to firms holding **physical infrastructure, network effects, proprietary real-world data, regulatory licenses, or positional assets**.

---

## 3. Price Bifurcation & the "Chess Economy"

![Price Bifurcation and the Chess Economy](figures/fig8_price_bifurcation_and_chess_economy.png)

### Three-Sector Equilibrium (`bifurcation.py`, `A-018`)

Extending the Material sector ($M$) into a Walras-consistent three-sector economy with Stone-Geary preferences above exact M-unit subsistence ($\bar{m} = 0.221$ OECD / $0.295$ Developing, calibrated to Module 1's annual baskets):

```math
I = Y_M + P_P Q_P + P_H Y_H, \qquad P_P Q_P = \frac{\beta_P}{\beta_M}(Y_M - \bar{m}), \qquad P_H Y_H = \frac{\beta_H}{\beta_M}(Y_M - \bar{m})
```

- **Bifurcation of living costs (Panel A, Oligopoly):** Relative to 2026 (= 1.00× identically), real material unit costs (`1 / Y_M`) fall to **0.17×** in `Abundant Solar` and **0.12×** in `Fusion`, while fixed-supply **Positional Goods ($`P_P / P_M`$)** surge **7.06×** (Solar) to **10.11×** (Fusion) in OECD economies (and **3.05× → 6.42×** in Developing economies).
- **Independent skill migration & the Chess Economy wage floor (Panel B, `Abundant Solar`, Commoditized AI):** Holding total 2026 baseline workforce hours strictly fixed, cognitive and physical workers independently migrate into exclusively human services ($H$) until skill-relative wages equilibrate (or hit the 92% reallocation bound as Material automation saturates!):
  - **Asymmetric migration:** In OECD `Constrained_Transition` (Oligopoly), **59% of cognitive workers** migrate out of Material production into $H$ while **79% of physical workers stay** in $M$. By `Abundant Solar`, OECD reaches the **92% Chess Economy reallocation bound** (Material human share just **0.4% of GDP**); in Developing economies, **97% of cognitive workers** shift first while **82% of physical workers stay** in $M$ under Solar, before Fusion drives Developing Chess workforce to **88.3%**.
  - **Narrow Authenticity ($\beta_H = 0.03$, synthetic entertainment/companions dominate):** Total OECD 3-sector human labor share collapses to **3.6% of GDP**, with Chess wages at ≈$19.3/hr in material terms.
  - **Baseline Authenticity ($\beta_H = 0.12$):** Total OECD human share stabilizes at **12.0% of GDP** (virtually all in $H$), lifting the real material wage in $H$ to **$59.9–$71.0/hr** (and **$85.8/hr** under Fusion).
  - **Human-Centric Economy ($\beta_H = 0.30$):** Total OECD human share rebounds to **29.7% of GDP**, with material-equivalent wages reaching **$223.3/hr**—yet positional prices ($P_P$) rise alongside total wealth, so labor never catches up to prime-asset owners without equity ownership or redistribution.

---

## 4. Inequality, Redistribution & Global Divergence

![Inequality and Redistribution Regimes](figures/fig9_inequality_and_redistribution.png)

### Five-Tier Distribution Outcomes (`distribution.py`, `A-019`–`A-020`)

Calibrating five household cohorts (`Bottom 50%`, `Middle 40%`, `Next 9%`, `Top 0.9%`, `Top 0.1%`) to World Inequality Database (WID) wealth shares (Bottom 50% holds 1–2% of financial capital and 4–5% of positional real estate; Top 1% holds 36–48% of financial capital and 75–85% of frontier monopoly equity). Note that 2026 Baseline Gini (`0.52` OECD, `0.58` Developing) measures **pre-tax market income** (between-cohort lower bound across 5 tiers, compared with ≈0.31–0.38 post-tax disposable Gini in OECD today). Composite welfare uses the exact **Stone-Geary Cost-of-Living Index (COLI)**—deflating only discretionary spending above local subsistence by positional/service price inflation while keeping subsistence at $P_M = 1$:

| Regime (`Abundant Solar`, Oligopoly) | OECD Gini | OECD Top 1% | OECD Bottom 50% Material (Stone-Geary Composite) | OECD Public Dividend | Developing Gini | Developing Bottom 50% Material (Local / OECD Baskets) |
|---|---:|---:|---:|---:|---:|---:|
| **2026 Baseline (Laissez-Faire, pre-tax)** | 0.52 | 16.2% | $17,240 ($17,240) | $0 | 0.58 | $2,118 (1.15× Local / 0.25× OECD) |
| **Laissez-Faire** (zero transfer) | **0.68** | **27.9%** | $46,089 ($28,379) | $0 | **0.72** | $2,839 (1.55× Local / 0.33× OECD) |
| **Patronage** (5–8% rent tax) | 0.65 | 26.4% | $62,177 ($36,891) | $17,407 | 0.69 | $3,726 (2.03× Local / 0.44× OECD) |
| **Tax-Funded Universal Basic Income (UBI)** (30% cap/land, 45% monop.) | 0.48 | 19.2% | $141,581 ($78,903) | $103,397 | 0.52 | $8,095 (4.41× Local / 0.95× OECD) |
| **Universal Basic Equity (UBE)** (35% citizen stake + 10–20% tax) | **0.41** | **16.8%** | **$173,259 ($95,663)** | **$138,055** | **0.46** | **$9,796 (5.34× Local / 1.16× OECD)** |

- **Why UBE outperforms Tax-Funded UBI structurally (preview of Module 4):** Both compress the Gini well below 2026 pre-tax levels (0.41–0.48) and lift OECD Bottom 50% real purchasing power **8.2×–10.0× in Material terms** (**4.6×–5.5× in Stone-Geary Composite terms**). The strategic difference explored in Module 4 is *political durability*: tax-funded UBI depends on annual legislative coalitions *after* labor loses bargaining power, whereas pre-committed citizen equity (UBE) anchors property rights in the productive capital stock.
- **Why Domestic Redistribution Alone Doesn't Solve Global Divergence:** Look at Panel B of Figure 9. Under our true-ASI baseline, an ambitious 35% domestic UBE lifts Developing Bottom 50% real material income to **$9,796/yr** (**5.34×** local subsistence, **1.16×** of an OECD-standard material life—rising to **2.36×** under Fusion), while OECD Bottom 50% reaches **$173,259/yr** (**20.43×** OECD baskets)—still an ~18× global chasm whose resolution depends on **open capital-goods diffusion, trade, and cross-border access to compute/robotics** (Module 4).

---

## Limitations & Handoff to Modules 3 & 4

Module 2 is a **comparative-statics general equilibrium** model; it intentionally leaves two critical dynamics for the next modules:

1. **Module 3 (Transition Dynamics & Demographics):** How do debt deflation, unemployment spikes during the 5–15 year cognitive-vs.-physical automation gap, robotic factory buildout lags, and demographic/longevity shifts unfold year-by-year from 2026 to 2056+?
2. **Module 4 (Game Theory, Social Contracts & Geopolitics):** If capital owners no longer need human workers or soldiers, under what strategic conditions are UBI or UBE *incentive-compatible* domestically—and do Frontier AI nations export cheap robots/open weights to Developing nations (**Open Diffusion**) or lock them out (**Mercantilist Export Controls**)?

---

*Interactive exploration:* Download or clone the repo and open [results/module2/module2_explorer.html](../results/module2/module2_explorer.html) locally in a browser (GitHub displays raw HTML source for `.html` files), or inspect raw outputs in [results/module2/summary.json](../results/module2/summary.json) and [results/module2/distribution_table.csv](../results/module2/distribution_table.csv).
