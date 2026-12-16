# DCF Studio — Vercel

Interactive discounted cash flow valuation app. Python FastAPI backend, served with a responsive browser UI.

## Run locally

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload
```
Open http://127.0.0.1:8000.

## Inputs and model

Percentages are entered as percent points (25 = 25%). Financial values (revenue, cash, debt and shares) use the selected unit. The model forecasts FCFF from EBIT, cash taxes, D&A, capital expenditure, and incremental working capital; discounts forecast cash flows at WACC; calculates terminal value with Gordon growth; and bridges enterprise value to equity value.

