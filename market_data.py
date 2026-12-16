"""Optional market-data helpers. yfinance is unofficial and may be unavailable."""
import yfinance as yf

def fetch_company(ticker):
    t = yf.Ticker(ticker.strip().upper())
    info = t.get_info()
    hist = t.history(period="5y", auto_adjust=True)
    financials = t.financials
    def latest(row):
        try:
            v = financials.loc[row].dropna()
            return float(v.iloc[0]) if len(v) else None
        except Exception:
            return None
    return {
      "name": info.get("longName") or ticker.upper(),
      "currency": info.get("currency", "USD"),
      "price": info.get("currentPrice") or info.get("regularMarketPrice"),
      "shares": info.get("sharesOutstanding"),
      "cash": info.get("totalCash"),
      "debt": info.get("totalDebt"),
      "revenue": latest("Total Revenue"),
      "ebit": latest("EBIT"),
      "history": hist,
      "info": info,
    }
