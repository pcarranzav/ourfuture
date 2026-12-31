"""Fisher debt-deflation, mortgage repricing, and household balance-sheet bifurcation (2026–2056).

Compares three monetary regimes when reproducible material costs deflate sharply while fixed
positional land appreciates:
  1. CPI_2pct_Target         (Central bank expands nominal money so Material CPI rises +2%/yr)
  2. NGDP_5pct_Target        (Central bank targets steady 5%/yr Nominal GDP growth)
  3. Fixed_Money_Deflation   (Passive / hard-money supply: nominal Material prices fall with 1 / Y_M)

Tracks real net worth and Loan-to-Value (LTV) across four household balance-sheet archetypes:
  - Prime Urban Homeowner (80% starting LTV on positional-land-dominated home)
  - Abundant-Land Mortgaged Homeowner (80% starting LTV on structure-dominated home)
  - Renting Knowledge Worker (zero capital/property; relies on labor income)
  - Frontier Capital Holder (equity portfolio compounding with capital/land/monopoly rents)

See docs/decisions-and-assumptions.md entry A-024.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MonetaryRegimeSpec:
    """Central bank nominal anchor governing the Material price level P_M(t)."""

    name: str
    mode: str  # "cpi_2pct", "ngdp_5pct", or "fixed_money"
    target_rate: float
    description: str


def default_monetary_regimes() -> list[MonetaryRegimeSpec]:
    """Three canonical monetary regimes during rapid material deflation."""
    return [
        MonetaryRegimeSpec(
            name="CPI_2pct_Target",
            mode="cpi_2pct",
            target_rate=0.02,
            description="Central bank expands nominal liquidity so reproducible Material prices rise +2%/yr; prevents Fisher debt-deflation while nominal prime land booms.",
        ),
        MonetaryRegimeSpec(
            name="NGDP_5pct_Target",
            mode="ngdp_5pct",
            target_rate=0.05,
            description="Central bank targets +5%/yr Nominal GDP growth; lets nominal material prices fall mildly during boom years without triggering severe debt spirals.",
        ),
        MonetaryRegimeSpec(
            name="Fixed_Money_Deflation",
            mode="fixed_money",
            target_rate=0.0,
            description="Hard-money / passive monetary supply: nominal Material prices drop 1-for-1 with real productivity (1/Y_M), inflating real fixed-rate debt burdens and driving mortgaged exurban homes underwater.",
        ),
    ]


def simulate_debt_and_asset_repricing(
    transition_annual: list[dict[str, float | int | str]],
    monetary_regime: MonetaryRegimeSpec,
    initial_ltv: float = 0.80,
    mortgage_term_years: int = 30,
    nominal_mortgage_rate: float = 0.055,
) -> dict[str, object]:
    """Simulate real debt burdens, mortgage LTV, and balance-sheet bifurcation from 2026–2056.

    Exact Fisher identity:
      real_debt(t) = nominal_remaining_principal(t) / P_M_nominal(t)
    where P_M_nominal(2026) = 1.0 identically, and both NGDP_5pct_Target and Fixed_Money_Deflation
    use the identical 3-sector GDP quantity equation (M*V = P_M * GDP_M).
    Shelter land/structure shares and robotic deflation rates are parameterized directly from
    Module 1 `shelter.py` for OECD vs. Developing economies.
    """
    if not (0.0 < initial_ltv < 1.0):
        raise ValueError("initial_ltv must lie in (0, 1)")

    economy = str(transition_annual[0].get("economy", "OECD"))

    # Standard 30-year fixed-rate level-payment amortization schedule (per $1 of initial home value)
    r_m = nominal_mortgage_rate
    pmt_factor = (r_m * (1.0 + r_m) ** mortgage_term_years) / ((1.0 + r_m) ** mortgage_term_years - 1.0)

    def remaining_nominal_principal(init_debt: float, elapsed_yrs: int) -> float:
        if elapsed_yrs <= 0:
            return init_debt
        if elapsed_yrs >= mortgage_term_years:
            return 0.0
        rem = init_debt * (
            ((1.0 + r_m) ** mortgage_term_years - (1.0 + r_m) ** elapsed_yrs)
            / ((1.0 + r_m) ** mortgage_term_years - 1.0)
        )
        return max(0.0, rem)

    # Economy-specific starting 2026 shelter shares & robotic construction deflation (Module 1 shelter.py):
    # - OECD Rural: 88.6% structure ($195k -> $60k = -69.2% deflation), 11.4% land; Prime Urban: 77.2% land / 22.8% struct
    # - Developing Rural: 86.9% structure ($53k -> $36k = -32.1% deflation), 13.1% land; Prime Urban: 70.0% land / 30.0% struct
    if economy == "Developing":
        rural_struct_share_0 = 0.869
        rural_land_share_0 = 0.131
        prime_struct_share_0 = 0.300
        prime_land_share_0 = 0.700
        max_struct_deflation = 0.321
    else:
        rural_struct_share_0 = 0.886
        rural_land_share_0 = 0.114
        prime_struct_share_0 = 0.228
        prime_land_share_0 = 0.772
        max_struct_deflation = 0.692

    base_gdp_usd = float(transition_annual[0]["gdp_per_capita_material_usd"])
    base_wc = float(transition_annual[0]["w_c_usd_hr"])

    rows: list[dict[str, float | int | str]] = []
    capital_wealth_index = 1.0

    for idx, row in enumerate(transition_annual):
        yr = int(row["year"])
        elapsed = yr - 2026
        gdp_usd = float(row["gdp_per_capita_material_usd"])
        gdp_mult = gdp_usd / base_gdp_usd
        p_p_real = float(row["positional_price_index"])  # Real positional land price in M-units
        phys_sat = float(row["phys_robot_saturation_pct"]) / 100.0

        # Nominal Material price level P_M_nom(t) (equals 1.0 in 2026)
        if monetary_regime.mode == "cpi_2pct":
            p_m_nom = (1.0 + monetary_regime.target_rate) ** elapsed
        elif monetary_regime.mode == "ngdp_5pct":
            # Nominal GDP grows at +5%/yr; P_M_nom = NGDP_index / real_GDP_mult
            ngdp_idx = (1.0 + monetary_regime.target_rate) ** elapsed
            p_m_nom = ngdp_idx / max(0.2, gdp_mult)
        elif monetary_regime.mode == "fixed_money":
            # Fixed nominal money velocity (M*V = const) => P_M_nom = 1 / real_GDP_mult
            p_m_nom = 1.0 / max(0.2, gdp_mult)
        else:
            raise ValueError(f"Unknown monetary mode: {monetary_regime.mode}")

        # Real value of a $1 fixed nominal debt contract (Fisher debt-deflation multiplier!)
        real_debt_burden_per_nom_dollar = 1.0 / p_m_nom

        # Real replacement value of structures drops with economy-specific Module 1 robotic deflation
        struct_real_index = 1.0 - max_struct_deflation * phys_sat

        # 1. Abundant-land rural/exurban home (structure deflates, abundant land holds steady at ~1.0x real)
        rural_home_real_val = rural_struct_share_0 * struct_real_index + rural_land_share_0 * 1.0
        nom_debt = remaining_nominal_principal(initial_ltv, elapsed)
        real_debt = nom_debt / p_m_nom
        rural_ltv = (real_debt / rural_home_real_val) if rural_home_real_val > 1e-6 else 9.99
        rural_net_equity = rural_home_real_val - real_debt  # Starts at (1 - initial_ltv) = 0.20 in 2026

        # 2. Prime urban home (positional land scales with P_P_real, structure deflates)
        prime_home_real_val = prime_struct_share_0 * struct_real_index + prime_land_share_0 * p_p_real
        prime_ltv = (real_debt / prime_home_real_val) if prime_home_real_val > 1e-6 else 9.99
        prime_net_equity = prime_home_real_val - real_debt

        # 3. Renting Knowledge Worker real market-wage income index (pre-redistribution cognitive wage / 2026)
        renting_worker_wage_idx = float(row["w_c_usd_hr"]) / max(1e-6, base_wc)

        # 4. Real annual debt-service payment ratio vs 2026 (fixed nominal mortgage payment / P_M_nom)
        real_payment_index = (pmt_factor * initial_ltv / p_m_nom) / (pmt_factor * initial_ltv)

        # 5. Capital-holder real wealth index (scales with real non-labor income share * real GDP)
        cap_share_now = 1.0 - float(row["total_human_labor_share_pct"]) / 100.0
        cap_share_0 = 1.0 - float(transition_annual[0]["total_human_labor_share_pct"]) / 100.0
        capital_wealth_index = (cap_share_now / max(1e-6, cap_share_0)) * gdp_mult

        rows.append(
            {
                "year": yr,
                "monetary_regime": monetary_regime.name,
                "p_m_nominal_index": round(p_m_nom, 4),
                "real_debt_burden_multiplier": round(real_debt_burden_per_nom_dollar, 3),
                "real_mortgage_payment_index": round(real_payment_index, 3),
                "rural_home_real_value_idx": round(rural_home_real_val, 3),
                "rural_mortgage_ltv_pct": round(rural_ltv * 100.0, 1),
                "rural_net_equity_idx": round(rural_net_equity, 3),
                "prime_home_real_value_idx": round(prime_home_real_val, 3),
                "prime_mortgage_ltv_pct": round(prime_ltv * 100.0, 1),
                "prime_net_equity_idx": round(prime_net_equity, 3),
                "renting_worker_wage_idx": round(renting_worker_wage_idx, 3),
                "frontier_capital_wealth_idx": round(capital_wealth_index, 2),
                "is_rural_underwater": rural_ltv > 1.0,
            }
        )

    peak_rural_ltv_row = max(rows, key=lambda r: float(r["rural_mortgage_ltv_pct"]))
    underwater_years = sum(1 for r in rows if bool(r["is_rural_underwater"]))
    peak_debt_mult_row = max(rows, key=lambda r: float(r["real_debt_burden_multiplier"]))

    return {
        "monetary_regime": monetary_regime.name,
        "initial_ltv": initial_ltv,
        "summary": {
            "peak_rural_ltv_pct": peak_rural_ltv_row["rural_mortgage_ltv_pct"],
            "peak_rural_ltv_year": peak_rural_ltv_row["year"],
            "rural_underwater_years": underwater_years,
            "peak_real_debt_multiplier": peak_debt_mult_row["real_debt_burden_multiplier"],
            "prime_equity_2050_multiple": round(
                next(float(r["prime_net_equity_idx"]) for r in rows if r["year"] == 2050) / (1.0 - initial_ltv),
                1,
            ),
            "renting_worker_wage_2050_idx": next(
                float(r["renting_worker_wage_idx"]) for r in rows if r["year"] == 2050
            ),
            "capital_wealth_2050_idx": next(
                float(r["frontier_capital_wealth_idx"]) for r in rows if r["year"] == 2050
            ),
        },
        "annual": rows,
    }
