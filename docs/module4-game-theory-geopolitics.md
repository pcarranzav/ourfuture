# Module 4: Game Theory, Social Contracts & Geopolitics

*Evergreen methodology, game-theoretic proofs, and strategic results report for Module 4 of `ourfuture`. All underlying assumptions and structural choices are logged in [decisions-and-assumptions.md](decisions-and-assumptions.md) (`A-026`–`A-030`), and all acronyms and concepts are defined in [glossary.md](glossary.md).*

> **Epistemic Note:** Unlike Module 1's thermodynamic and engineering cost floors, Module 4 models **stylized strategic games** (calibrated to Acemoglu–Robinson, Selectorate Theory, and Module 2 outputs). Treat exact payoff entries, tipping points ($\rho_{\text{race}} \approx 0.59$), and phase boundaries as **illustrative structural sensitivities** showing *which mechanisms drive divergence*—not physical constants.

---

## Executive Summary

Modules 1–3 answered what is **physically possible** and **macroeconomically implied**: the core 4-commodity physical input floor becomes remarkably inexpensive (`$228/mo` per person in an Organisation for Economic Co-operation and Development (OECD)-standard abundant-land setup under Abundant Solar, `$94/mo` for developing local subsistence), yet near-perfect Artificial Superintelligence (ASI) substitutability collapses market labor share toward `0.35%–2.2%`, inflates fixed positional land `7–10×`, and opens a `2026–2040` transition window during which legacy payroll-tax states crack.

Module 4 models **who gets what—and why—once human labor and human soldiers are no longer strictly necessary**. All real citizen welfare multiples below divide constant-2026 material-USD incomes by 2026 baseline annual baskets (`$8,484/yr` OECD / `$1,836/yr` Developing local, matching Module 2's exact zero-double-counting convention) and also report **Stone-Geary Composite** welfare after positional land inflation. Solving three interlocking game-theoretic models yields four core strategic results:

1. **The Timing of Pre-Commitment Decides the Domestic Social Contract (`domestic_bargaining.py`):** In our two-period Acemoglu–Robinson / Selectorate bargaining game (Period 1: `2026–2036` pre-automation leverage window; Period 2: `2040+` post-automation world), **Subgame-Perfect Equilibria (SPE)** partition into distinct regimes across institutional commitment depth ($\kappa$) and **All-In Coercion & Elite Coup-Proofing Cost** ($c_{\text{sec}}$), expressed as fractions of post-automation Gross Domestic Product (GDP, $Y_2$):
   - **Pre-Committed Constitutional Universal Basic Equity (UBE)** (`30.0%` GDP share in OECD = **15.98×** OECD material baskets / **7.57×** Stone-Geary composite baskets after land inflation; `28.0%` in Developing = **4.59×** local material / **3.30×** composite) is self-enforcing when constitutional asset lock-in occurs during Period 1 with high reversal cost ($\kappa \ge 0.28$ OECD / $\ge 0.30$ Developing at baseline security cost). Constitutional property lock-in carries full reversal penalty $\kappa \cdot Y_2$, making it strictly more commitment-credible per unit of transfer than annual legislative transfers (`0.68 × κ`).
   - **Fragile Annual Tax-Funded Universal Basic Income (UBI)** (`18.0%` GDP in OECD = **9.59×** material / **4.77×** composite; `17.0%` in Developing = **2.79×** local material / **2.15×** composite) survives under moderate democratic norms ($\kappa \in [0.18, 0.26]$ OECD / $[0.20, 0.28]$ Developing), where full `30%` equity lock-in is not yet credible and transfers remain exposed to the **time-inconsistency problem** if norms erode.
   - **Bread-and-Circuses Subsistence Patronage** (`6.5%` GDP in OECD = **3.46×** material / **2.08×** composite; `7.5%` in Developing = **1.23×** local material / **1.15×** composite) dominates **Neo-Feudal Coercion** across realistic all-in coercion & coup-proofing costs ($`c_{\text{sec}} \ge 5.5\%`$ of GDP in OECD; $`\ge 7.0\%`$ in Developing). Because Module 1 makes physical necessities extraordinarily cheap relative to `6.78×` post-abundance GDP, rational elites find it strictly cheaper to pacify citizens with abundant material goods and synthetic media than to maintain a coup-proof repressive apparatus—even while stripping citizens of political voice and positional upward mobility.
   - **Neo-Feudal Coercion** (`1.0%` residual share = **0.53×** OECD / **0.16×** Developing baskets—falling **below the `1.0×` subsistence floor!**) emerges in the bottom-left corner where *both* institutional depth collapses ($\kappa \le 0.08$ OECD / $\le 0.14$ Developing) *and* all-in autonomous policing plus elite coup-proofing falls below `4.0%` of GDP in OECD (`5.5%` in Developing). *Adversarial caveat:* if autonomous security + elite alignment truly dropped below `1%` of GDP with zero coup risk, coercion would beat patronage even more broadly.
2. **Zero-Sum International ASI Races Force State-Fused National Champions (`state_capture.py`):** In a `3 × 3` strategic game between a leading Frontier AI Lab and its Host Sovereign State under international race pressure ($\rho_{\text{race}} \in [0, 1]$), three distinct strategic zones emerge:
   - **Unique Cooperative Nash Equilibrium ($\rho_{\text{race}} \lt 0.252$):** `Constitutional_UBE_Tax` with `Share_Equity_Comply` is the unique pure-strategy Nash equilibrium.
   - **Dual-Equilibrium Coordination Zone ($\rho_{\text{race}} \in [0.252, 0.587]$):** Both Cooperative UBE and State-Fused Capture are strict pure-strategy Nash equilibria; the State's legislative / Stackelberg focal-point leadership selects Cooperative UBE (`State 73.0 vs. 65.4` at $\rho_{\text{race}} = 0.50$).
   - **Unique Capture Equilibrium ($\rho_{\text{race}} \ge 0.588$, `0.60` on grid):** Cooperative UBE ceases to be a Nash equilibrium because compliance slowdown risks losing the ASI race to a foreign rival—tipping irreversibly to **`(Regulatory_Capture_Lobby, Protect_National_Champion)`** (a **State-Fused Singleton**). Crucially, designing **Velocity-Preserving Sovereign Equity** (passive non-voting sovereign wealth stakes with zero operational slowdown) keeps Cooperative Constitutional UBE a strict, State-dominant Nash equilibrium across the entire $\rho_{\text{race}} \in [0, 1]$ spectrum (`State payoff 81.6 vs. 76.0` at $\rho_{\text{race}} = 0.88$, though lobbying capture remains a competing Nash equilibrium requiring democratic vigilance).
3. **Why Non-Compute Nations Don't Inevitably Starve—Unless a Mercantilist Cartel Forms (`geopolitics.py`):** Partitioning humanity's `8.20B` population into **Frontier Superpowers** (`1.80B`), **Resource-Rich States** (`1.90B` holding `66%` of Module 1 copper, lithium, and Neodymium-Praseodymium (NdPr)), and **Labor-Abundant Developing Economies** (`4.50B` historically reliant on Business Process Outsourcing (BPO) and low-wage manufacturing):
   - Under **`Open_Commodity_Diffusion`** (open-weight AI + competitive robot exports near Module 1 cost floors), *every* bloc gains dramatically: Labor-Abundant Developing economies climb from `1.10×` (2026) to **0.58× OECD-standard baskets** (**2.72×** local subsistence baskets) via domestic solar, open weights, and affordable robotics (`World Average: 3.53×` OECD baskets; Frontier-to-Labor welfare ratio `19.28×`).
   - Under **`Mercantilist_Export_Controls`** (a Frontier compute/robotics export cartel), Resource-Rich states retaliate with mineral counter-embargoes (raising Frontier buildout costs `35%` while earning `2.26×` OECD baskets via mineral rents), whereas **Labor-Abundant Developing economies suffer catastrophic terms-of-trade collapse** to **0.05× OECD baskets** (**0.27×** local subsistence, instability index `0.82`, Frontier-to-Labor gap **`139.8×`**).
   - Under **`Bipolar_Tech_Bloc_Competition`** (two rival superpowers competing for mineral supply and diplomatic alignment), **Resource-Rich States win a dual-bloc bidding war** (**4.51×** OECD baskets, higher than even Open Diffusion!), while rival superpower hardware subsidies rescue **Labor-Abundant Developing economies** to **0.39× OECD baskets** (**1.85×** local subsistence, gap `21.87×`).
4. **Why Bipolar Competition Is the Default Non-Cooperative Nash Equilibrium:** In the symmetric 2-Superpower export-policy game (`Open_Export`, `Subsidize_Ally_Bloc`, `Restrict_Cartel`), `Subsidize_Ally_Bloc` strictly dominates both `Open_Export` and `Restrict_Cartel` (unilateral restriction loses `48 vs. 94` as the rival sweeps global minerals and tech standards). Thus **`(Subsidize_Ally_Bloc, Subsidize_Ally_Bloc)`** (Bipolar Tech-Bloc Competition) is the unique non-cooperative Nash equilibrium—making a global Mercantilist Cartel unlikely *unless* one lab/state achieves a true global **Singleton**, while treaty-backed **`Open_Commodity_Diffusion`** remains Pareto-superior (`84 vs. 76`) for both superpowers and the world.

---

## 1. Domestic Social-Contract Bargaining (`domestic_bargaining.py`)

### 1.1 Extensive-Form Game Structure (`A-026`, `A-027`)

Following Acemoglu & Robinson (2000, 2006) and Bueno de Mesquita et al. (2003) (*Selectorate Theory*), we model a two-period game between **Capital/Frontier Elites ($E$)** (top `10%` controlling post-ASI compute, robotics, and prime land) and **Citizens ($C$)** (`90%` of population), harmonized directly to Module 2's 2026 baseline GDP/capita (`$60,000` OECD / `$8,500` Developing, `A-016`):

- **Period 1 (`2026–2036`, normalized GDP $Y_1 = 1.0$):** Citizens still hold labor, electoral, and human security leverage (`p1 = 0.64` OECD / `0.61` Developing base leverage). Deeper democratic institutions ($\kappa$) expand the winning coalition and scale effective Period-1 citizen expropriation/revolt leverage $`p_{1,\mathrm{eff}} = \min(0.85, p_1(0.04 + 2.55\kappa))`$. Elite offers one of three contracts: `Lock_In_UBE` (constitutional sovereign wealth equity), `Promise_Annual_UBI` (legislative tax transfer), or `Deny_Concessions`.
- **Period 2 (`2040+`, post-automation GDP $Y_2 = 6.78\times$ OECD / $3.19\times$ Developing from Module 2):** Human labor share drops toward `2%` and citizen revolt leverage collapses to $p_2 = 0.14$ (OECD) / `0.18` (Developing). Breaking constitutional UBE property titles incurs full reversal cost $\kappa \cdot Y_2$, whereas cutting annual legislative UBI incurs a discounted norm penalty (`0.68 × κ × Y_2`). Elite chooses by backward induction among honoring the contract, cutting transfers to minimal **Bread-and-Circuses Patronage** ($`s_{\text{pac}} \ge 6.5\%`$ OECD / `7.5%` Developing of $Y_2$, anchored to Module 1's physical floor plus digital comfort), or deploying **Autonomous Coercion** at annual **All-In Coercion & Elite Coup-Proofing Cost** $c_{\text{sec}} \cdot Y_2$ (which covers robotic policing, surveillance, and loyalty/coup-proofing rents among the security apparatus, slashing citizen revolt probability by `80%`).

![Domestic Social-Contract SPE Phase Diagram](figures/fig14_domestic_phase_diagram.png)

*Figure 14: Exact backward-induction Subgame-Perfect Equilibrium (SPE) phase diagrams across institutional commitment depth κ (horizontal) and all-in coercion & coup-proofing cost c_sec (vertical) for OECD (left, 2026 baseline inside Pre-Committed UBE at κ = 0.28) and Developing economies (right, 2026 baseline inside Bread-and-Circuses at κ = 0.16).*

![Citizen Material Welfare by Social Contract](figures/fig17_citizen_welfare_contracts.png)

*Figure 17: Real post-singularity citizen material welfare (expressed in constant-2026 baseline baskets per citizen, zero deflation double-counting) across the four canonical domestic social contracts in OECD (left) and Developing economies (right).*

### 1.2 Canonical Domestic Equilibria (Verified Zero Profitable Unilateral Deviation)

| Economy | Canonical Scenario (`κ`, `c_sec`) | SPE Equilibrium Regime | P1 Elite Offer | P2 Share | Citizen Material Income (2026 USD/yr) | Material Baskets / Citizen | Stone-Geary Composite Baskets* |
|---|---|---|---:|---:|---:|---:|---:|
| **OECD** | Constitutional Equity (`0.30, 0.10`) | `Pre_Committed_UBE` | `Lock_In_UBE` | **30.0%** | $135,600 | **15.98×** OECD | **7.57×** ($64,237) |
| **OECD** | Democratic Tax-UBI (`0.20, 0.10`) | `Fragile_Annual_UBI` | `Promise_Annual_UBI` | **18.0%** | $81,360 | **9.59×** OECD | **4.77×** ($40,447) |
| **OECD** | Weak Institutions (`0.06, 0.10`) | `Bread_and_Circuses_Patronage` | `Deny_Concessions` | **6.5%** | $29,380 | **3.46×** OECD | **2.08×** ($17,649) |
| **OECD** | Autocracy + Cheap Drones (`0.04, 0.025`) | `Neo_Feudal_Coercion` | `Deny_Concessions` | **1.0%** | $4,520 | **0.53×** OECD | **0.53×** ($4,520) |
| **Developing** | Constitutional Equity (`0.30, 0.11`) | `Pre_Committed_UBE` | `Lock_In_UBE` | **28.0%** | $8,436 | **4.59×** Local | **3.30×** ($6,067) |
| **Developing** | Democratic Tax-UBI (`0.20, 0.11`) | `Fragile_Annual_UBI` | `Promise_Annual_UBI` | **17.0%** | $5,122 | **2.79×** Local | **2.15×** ($3,942) |
| **Developing** | Weak Institutions (`0.06, 0.11`) | `Bread_and_Circuses_Patronage` | `Deny_Concessions` | **7.5%** | $2,260 | **1.23×** Local | **1.15×** ($2,108) |
| **Developing** | Autocracy + Cheap Drones (`0.04, 0.025`) | `Neo_Feudal_Coercion` | `Deny_Concessions` | **1.0%** | $301 | **0.16×** Local | **0.16×** ($301) |

*\*Stone-Geary Composite Baskets deflate discretionary income above 1.0× subsistence by Module 2's positional-land Cost-of-Living Index (COLI, `2.28×` OECD / `1.56×` Developing)—showing true purchasing power once prime urban real estate inflates.*

**Core Strategic Insight:** Notice the **narrow grey wedge (`Period-1 Disruptive Conflict`)** in OECD Figure 14A around $\kappa \in [0.10, 0.16]$ when institutional commitment is too weak to make Period-2 UBI/UBE credible yet citizens still possess moderate Period-1 leverage. When citizens *anticipate* Period-2 reneging or cheap coercion, rational citizens refuse to wait until their leverage disappears—triggering pre-emptive Period-1 conflict. Conversely, **locking in constitutional UBE equity during the 2026–2036 leverage window** is strictly Pareto-superior to conflict for *both* elites and citizens.

---

## 2. Frontier AI Lab vs. Host State Capture (`state_capture.py`)

Does a frontier Singleton or Vertical Oligopoly lab "eat the state," get nationalized, or fuse with the state? We model a `3 × 3` strategic game (`A-028`) between a domestic **Frontier AI Lab ($L$)** (`Share_Equity_Comply`, `Regulatory_Capture_Lobby`, `Offshore_Arbitrage`) and its **Host Sovereign State ($S$)** (`Constitutional_UBE_Tax`, `Nationalize_Command`, `Protect_National_Champion`), parameterized by international ASI race pressure $\rho_{\text{race}} \in [0, 1]$ and domestic rule of law (`0.70`), on a `0–100` strategic utility scale.

![Frontier AI Lab vs Host State Capture](figures/fig15_lab_vs_state_capture.png)

*Figure 15: Left (A): As international ASI race pressure crosses ρ_race ≈ 0.59 (0.60 on grid), baseline regulatory taxation ceases to be a Nash equilibrium and the game jumps to a State-Fused National Champion Singleton (solid curves). Right (B): Velocity-Preserving Sovereign Equity (dashed green curve) removes operational drag and preserves Cooperative Constitutional UBE as the State-dominant Nash equilibrium even at ρ_race = 0.88.*

| Scenario | Race Pressure ($\rho_{\text{race}}$) | Pure NE Count & Selection | Equilibrium Outcome | Lab Payoff | State Payoff |
|---|---:|---|---|---:|---:|
| **`Low_Race_Treaty`** | 0.15 | Unique Pure NE (`1`) | `Cooperative_Constitutional_UBE` | 66.5 | **82.1** |
| **`Moderate_Rivalry`** | 0.50 | Dual NE (`2`, State-led) | `Cooperative_Constitutional_UBE` | 63.0 | **73.0** |
| **`Existential_Superpower_Race`** | 0.88 | Unique Pure NE (`1`) | **`State_Fused_National_Champion_Singleton`** | **90.8** | 76.0 |
| **`High_Race_Velocity_Equity_Design`** | 0.88 | Dual NE (`2`, State-led) | **`Cooperative_Constitutional_UBE`** | 71.2 | **81.6** |

### Why Institutional Design Matters as Much as International Treaties

- **Command Nationalization Is Dominated in High-Race Worlds:** Forced state takeover incurs severe talent flight and bureaucratic drag (`-38 × ρ_race`), causing the state to lose the frontier lead—so labs know the state's threat to forcibly nationalize is rarely credible during an intense international race.
- **Compliance Friction Triggers Capture at $\rho_{\text{race}} \ge 0.59$:** Traditional adversarial regulation or complex compute taxes slow frontier deployment enough (`-26 × ρ_race`) that `Constitutional_UBE_Tax` ceases to be a Nash equilibrium; the Host State switches to `Protect_National_Champion`, handing the Lab massive monopoly rents (`90.8`) while sacrificing citizen equity—directly generating Module 2's **Buyout Singleton** political economy.
- **The Velocity-Preserving Equity Solution:** Taking a passive, non-voting **Sovereign Wealth Equity Stake** (minted at incorporation or in exchange for grid/compute permitting and legal clarity) captures citizen UBE dividends with minimal R&D drag (`-5 × ρ_race`). Although capture remains an alternative high-lab-rent NE in the dual-equilibrium zone, the Sovereign State holds legislative first-mover authority and selects `Cooperative_Constitutional_UBE` (`State 81.6 vs. 76.0`) all the way to $\rho_{\text{race}} = 1.0$.

---

## 3. Global Geopolitics: The 3-Bloc Diffusion & Trade Game (`geopolitics.py`)

To answer whether AI superpowers leave the rest of humanity behind, we partition the `8.20B` global population into three strategic sovereign blocs (`A-029`, `A-030`):

- **Frontier AI Superpowers (`1.80B`):** Control `90%` of frontier compute, Extreme Ultraviolet (EUV) / Application-Specific Integrated Circuit (ASIC) fabs, and robotics Intellectual Property (IP), but only `22%` of critical transition minerals.
- **Resource & Energy-Rich States (`1.90B`):** Control `66%` of Module 1 transition minerals (copper, lithium, NdPr) plus ultra-cheap sunbelt solar and hydro power.
- **Labor-Abundant Developing Economies (`4.50B`):** `55%` of humanity; hold `3%` of frontier compute and `12%` of critical minerals, with high (`58%`) historical exposure to BPO and low-wage manufacturing exports.

![3-Bloc International Diffusion & Welfare Gap](figures/fig16_geopolitics_3bloc.png)

*Figure 16: Left (A): Broad citizen material welfare (≈2045, in constant-2026 OECD baseline baskets) across all three global blocs under three trade regimes. Right (B): Mercantilist Export Controls crush Labor-Abundant welfare to 0.27× local subsistence and widen the Frontier/Labor gap to 139.8×, whereas Bipolar Tech-Bloc Competition cushions Labor-Abundant nations to 1.85× local subsistence.*

| International Regime (≈2045) | Bloc | Eff. GDP/Cap (USD) | Robot Price Premium | Terms of Trade | OECD Baskets / Person | Local Baskets / Person | Instability (0–1) | UBI/UBE Fiscal Feasibility |
|---|---|---:|---:|---:|---:|---:|---:|---|
| **`Open_Commodity_Diffusion`** | Frontier Superpowers (`1.8B`) | $197,568 | 1.00× | 1.00× | **11.18×** | 51.65× | 0.18 | High (Domestic Capital/UBE Surplus) |
| **`Open_Commodity_Diffusion`** | Resource-Rich States (`1.9B`) | $60,104 | 1.08× | 1.18× | **3.26×** | 15.11× | 0.20 | High (Sovereign Resource + Solar Fund) |
| **`Open_Commodity_Diffusion`** | Labor-Abundant Dev. (`4.5B`) | $11,171 | 1.15× | 0.92× | **0.58×** | **2.72×** | 0.28 | Moderate-High (Domestic Solar/Robotics Tax + Open AI) |
| **`Bipolar_Tech_Bloc_Competition`** | Frontier Superpowers (`1.8B`) | $160,808 | 1.12× | 0.96× | **8.53×** | 39.66× | 0.42 | High (National Champion Equity Tax) |
| **`Bipolar_Tech_Bloc_Competition`** | Resource-Rich States (`1.9B`) | $77,594 | **0.95×** | **1.38×** | **4.51×** | 20.81× | 0.26 | Very High (Dual-Bloc Bidding Rents) |
| **`Bipolar_Tech_Bloc_Competition`** | Labor-Abundant Dev. (`4.5B`) | $8,047 | 1.28× | 0.85× | **0.39×** | **1.85×** | 0.46 | Moderate (Bloc Infrastructure Credit + Local Solar) |
| **`Mercantilist_Export_Controls`** | Frontier Superpowers (`1.8B`) | $147,231 | 1.35× | 1.05× | **6.99×** | 32.76× | 0.52 | High (Cartel Monopoly Rents) |
| **`Mercantilist_Export_Controls`** | Resource-Rich States (`1.9B`) | $60,699 | 1.95× | 1.48× | **2.26×** | 10.76× | 0.44 | Moderate-High (Mineral Cartel Rents) |
| **`Mercantilist_Export_Controls`** | Labor-Abundant Dev. (`4.5B`) | **$2,817** | **3.40×** | **0.58×** | **0.05×** | **0.27×** | **0.82** | Critical Failure (No Tax Base, Expensive Imports) |

### The 2-Superpower Export-Control Game: Why Bipolar Rivalry Beats a Singleton Cartel

| Power A \ Power B | `Open_Export` | `Subsidize_Ally_Bloc` | `Restrict_Cartel` |
|---|---:|---:|---:|
| **`Open_Export`** | (`84`, `84`) — *Pareto Optimal* | (`66`, `88`) | (`90`, `52`) |
| **`Subsidize_Ally_Bloc`** | (`88`, `66`) | **(`76`, `76`) — *Unique Nash Eq.*** | (`94`, `48`) |
| **`Restrict_Cartel`** | (`52`, `90`) | (`48`, `94`) | (`68`, `68`) — *Unstable Cartel* |

**Strategic Takeaway for Global Equity & The 2026–2040 Foreign-Exchange (FX) Financing Bridge:** How do non-compute nations pay for UBI/UBE? **In steady state, they do not need to own frontier training clusters to fund local abundance—they need access to open-weight inference, sunbelt solar, and competitively priced physical robots.** Because physical goods are produced locally once solar + robots diffuse, domestic capital/land taxation inside a Labor-Abundant nation funds `1.85×–2.72×` local subsistence baskets under either **Bipolar Tech-Bloc Competition** or **Open Commodity Diffusion** (up from `1.10×` in 2026). **Critical transition caveat:** getting *from* 2026 *to* that automated steady state requires solving a **2026–2040 FX / Balance-of-Payments Financing Bridge**—importing the initial seed fleet of solar panels, inverters, inference chips, and robots right as traditional BPO and low-wage manufacturing exports shrink. Multilateral concessional green/robotics credit, bloc infrastructure financing, and open-hardware domestic robot assembly are therefore essential complements to open-weight AI models. The catastrophic poverty attractor remains a **Global Singleton or Binding Superpower Export Cartel** (`Mercantilist_Export_Controls`), which cuts off both open weights and robotics exports simultaneously—collapsing Labor-Abundant welfare to `0.27×` local subsistence.

---

## 4. Synthesis Across Modules 1–4 & Open Research Frontiers

Putting all four modules together reveals a unified causal chain from thermodynamics to geopolitics:

1. **Physics (Module 1)** makes the core 4-commodity physical input floor (`$228/mo` OECD-standard) thermodynamically cheap—but leaves **prime positional land** and **planetary thermal limits** scarce.
2. **Macroeconomics (Module 2)** shows that near-perfect ASI substitutability drives human material labor share toward `0.35%–2.2%`, making **market structure** (`Commoditized` vs. `Buyout Singleton`) and **pre-existing asset ownership** decisive.
3. **Transition & Demographics (Module 3)** shows that the **2026–2040 Messy Middle** hits payroll-tax states and leveraged rural homeowners *before* robotic abundance matures, while 21st-century populations diverge by `5.46B` humans across fertility, longevity, and cultural-selection regimes.
4. **Game Theory (Module 4)** demonstrates that **institutional pre-commitment during the 2026–2036 leverage window**, **velocity-preserving sovereign equity** (to neutralize ASI race capture), and **open-weight / multipolar robotics diffusion** (to prevent a global Mercantilist cartel) are the three decisive levers separating broad post-singularity prosperity from gilded patronage or global bifurcation.

### Limitations & Potential Module 5 Extensions

- **Aligned ASI Assumption (`D-002`):** Module 4 treats ASI as a controllable economic and strategic asset owned by labs or states. Future work could relax this to model **AI as an independent strategic actor** (principal-agent misalignment, multi-agent AI bargaining).
- **Endogenous Coalition Formation & Migration:** The 3-bloc model treats bloc membership as fixed; future extensions can model endogenous alignment switching by swing states and migration pressure feedback loops coupled to Module 3's Sub-Saharan Africa (SSA) demographic surge.

---

## Reproducibility

```bash
uv run python scripts/run_module4.py   # Regenerates results/module4/* and docs/figures/fig14–fig17
uv run pytest tests/test_module4.py -v # Verifies SPE optimality, Nash best-responses, and 3-bloc conservation
```

Interactive standalone explorer: `results/module4/module4_explorer.html` (and integrated into Act IV of the Living Research Atlas at `site/index.html`).
