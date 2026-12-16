# DCF Studio — Vercel

Interactive discounted cash flow valuation app. Python FastAPI backend, served with a responsive browser UI.

## Run locally

```powershell
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload
```
Open http://127.0.0.1:8000.

## Deploy to Vercel

1. Push this project to a GitHub, GitLab, or Bitbucket repository.
2. In Vercel, choose **Add New → Project** and import that repository.
3. Keep the detected Python/FastAPI settings and select **Deploy**. Vercel detects the FastAPI `app` in `api.py`; `vercel.json` declares the framework.

Alternatively, install the Vercel CLI and run `vercel` from this folder, then `vercel --prod` when ready. The Python runtime is supported by Vercel. No secrets are required for manual valuations. Public company data lookup uses yfinance and may be delayed/unavailable; use a licensed provider for production reliability.

## Inputs and model

Percentages are entered as percent points (25 = 25%). Financial values (revenue, cash, debt and shares) use the selected unit. The model forecasts FCFF from EBIT, cash taxes, D&A, capital expenditure, and incremental working capital; discounts forecast cash flows at WACC; calculates terminal value with Gordon growth; and bridges enterprise value to equity value.

