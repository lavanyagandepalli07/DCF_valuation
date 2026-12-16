"""DCF valuation calculations using unlevered free cash flow and WACC."""
from dataclasses import dataclass
import numpy as np
import pandas as pd

@dataclass
class DCFResult:
    projections: pd.DataFrame
    enterprise_value: float
    equity_value: float
    value_per_share: float
    terminal_value: float
    pv_terminal_value: float
    pv_forecast: float
    terminal_value_share: float

def run_dcf(revenue, ebit_margin, tax_rate, da_pct, capex_pct, nwc_pct,
            growth_rates, wacc, terminal_growth, cash, debt, shares):
    if wacc <= terminal_growth:
        raise ValueError("WACC must be greater than terminal growth rate.")
    if shares <= 0:
        raise ValueError("Diluted shares must be greater than zero.")
    years = np.arange(1, len(growth_rates) + 1)
    revenues = [float(revenue)]
    for growth in growth_rates:
        revenues.append(revenues[-1] * (1 + growth))
    rev = np.array(revenues[1:])
    ebit = rev * np.array([ebit_margin] * len(years))
    taxes = np.maximum(ebit, 0) * tax_rate
    da = rev * da_pct
    capex = rev * capex_pct
    nwc_change = np.diff(np.array(revenues)) * nwc_pct
    fcff = ebit - taxes + da - capex - nwc_change
    discount = 1 / (1 + wacc) ** years
    pv_fcff = fcff * discount
    terminal = fcff[-1] * (1 + terminal_growth) / (wacc - terminal_growth)
    pv_terminal = terminal / (1 + wacc) ** len(years)
    ev = float(pv_fcff.sum() + pv_terminal)
    eq = ev + cash - debt
    df = pd.DataFrame({"Year": years, "Revenue": rev, "Growth": growth_rates,
       "EBIT": ebit, "NOPAT": ebit-taxes, "D&A": da, "CapEx": capex,
       "Change in NWC": nwc_change, "FCFF": fcff, "Discount factor": discount,
       "PV of FCFF": pv_fcff})
    return DCFResult(df, ev, eq, eq/shares, float(terminal), float(pv_terminal),
                     float(pv_fcff.sum()), float(pv_terminal/ev) if ev else 0)

def sensitivity(revenue, margin, tax, da, capex, nwc, growths, wacc, tg,
                cash, debt, shares, wacc_range=0.02, tg_range=0.01):
    ws = np.linspace(max(0.001, wacc-wacc_range), wacc+wacc_range, 7)
    ts = np.linspace(max(-0.02, tg-tg_range), min(tg+tg_range, wacc-0.005), 7)
    out = []
    for t in ts:
        row = []
        for w in ws:
            row.append(run_dcf(revenue,margin,tax,da,capex,nwc,growths,w,t,cash,debt,shares).value_per_share)
        out.append(row)
    return pd.DataFrame(out, index=[f"{x:.1%}" for x in ts], columns=[f"{x:.1%}" for x in ws])
