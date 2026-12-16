import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from dcf import run_dcf, sensitivity

app = FastAPI(title="DCF Studio", description="Interactive discounted cash flow valuation")

class ValuationInput(BaseModel):
    revenue: float = Field(gt=0)
    margin: float
    tax: float = Field(ge=0, le=1)
    da: float = Field(ge=0, le=1)
    capex: float = Field(ge=0, le=1)
    nwc: float
    start_growth: float
    end_growth: float
    years: int = Field(ge=3, le=10)
    wacc: float = Field(gt=0, le=1)
    terminal_growth: float
    cash: float = 0
    debt: float = 0
    shares: float = Field(gt=0)

@app.get("/", response_class=HTMLResponse)
def index():
    return Path(__file__).parent.joinpath("index.html").read_text(encoding="utf-8")

@app.post("/api/valuation")
def valuation(inp: ValuationInput):
    growths = [inp.start_growth + (inp.end_growth-inp.start_growth)*i/(inp.years-1) for i in range(inp.years)]
    try:
        res = run_dcf(inp.revenue, inp.margin, inp.tax, inp.da, inp.capex,
                      inp.nwc, growths, inp.wacc, inp.terminal_growth,
                      inp.cash, inp.debt, inp.shares)
        sens = sensitivity(inp.revenue, inp.margin, inp.tax, inp.da, inp.capex,
                           inp.nwc, growths, inp.wacc, inp.terminal_growth,
                           inp.cash, inp.debt, inp.shares)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"enterprise_value":res.enterprise_value,"equity_value":res.equity_value,
            "value_per_share":res.value_per_share,"pv_forecast":res.pv_forecast,
            "pv_terminal":res.pv_terminal_value,"terminal_share":res.terminal_value_share,
            "projection":res.projections.to_dict(orient="records"),
            "sensitivity":{"rows":list(sens.index),"columns":list(sens.columns),"values":sens.values.tolist()}}

@app.get("/api/company/{ticker}")
def company(ticker: str):
    try:
        from market_data import fetch_company
        d=fetch_company(ticker)
        return {k:v for k,v in d.items() if k not in ("history","info")}
    except Exception as exc:
        raise HTTPException(status_code=502,detail=f"Could not load public data for {ticker}: {exc}") from exc
