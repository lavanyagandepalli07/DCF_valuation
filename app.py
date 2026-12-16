import streamlit as st
import plotly.graph_objects as go
from dcf import run_dcf, sensitivity

st.set_page_config(page_title="DCF Studio", page_icon="📈", layout="wide")
st.markdown("<style>.block-container{max-width:1440px;padding-top:2rem}.metric-card{background:#fff;padding:18px;border:1px solid #e8edf5;border-radius:14px}</style>", unsafe_allow_html=True)
st.title("📈 DCF Studio")
st.caption("A live-data assisted discounted cash flow valuation workspace")

with st.sidebar:
    st.header("Company & assumptions")
    ticker = st.text_input("Ticker", "AAPL").upper().strip()
    if st.button("↻ Load latest public data", use_container_width=True):
        with st.spinner("Fetching public company data…"):
            try:
                from market_data import fetch_company
                data = fetch_company(ticker)
                st.session_state.market = data
                st.success(f"Loaded {data['name']}")
            except Exception as e:
                st.error(f"Data lookup failed: {e}. Enter assumptions manually.")
    data = st.session_state.get("market", {})
    st.caption("Public data is sourced through yfinance and can be delayed, incomplete, or unavailable. Verify before investing.")
    st.divider()
    currency = st.text_input("Currency label", data.get("currency", "USD"))
    units = st.selectbox("Financial input units", ["Millions", "Billions", "Actuals"], index=0)
    scale = {"Millions":1_000_000, "Billions":1_000_000_000, "Actuals":1}[units]
    rev_default = (data.get("revenue") or 400_000_000_000)/scale
    revenue = st.number_input(f"Latest revenue ({units.lower()})", min_value=0.0, value=float(rev_default), step=10.0)
    margin_default = max(-0.5,min(0.8,(data.get("ebit") or revenue*scale*0.25)/(revenue*scale))) if revenue else .25
    margin = st.number_input("EBIT margin", 0.0, 1.0, float(margin_default), .01, format="%.1f")
    tax = st.number_input("Tax rate", 0.0, 0.6, .21, .01, format="%.1f")
    st.subheader("Cash flow assumptions")
    horizon = st.slider("Forecast period", 3, 10, 5)
    start_growth = st.number_input("Year 1 revenue growth", -0.5, 1.0, .08, .01, format="%.1f") / 100
    end_growth = st.number_input("Final year revenue growth", -0.5, 1.0, .04, .01, format="%.1f") / 100
    da_pct = st.number_input("D&A / revenue", 0.0, .3, .04, .005, format="%.1f") / 100
    capex_pct = st.number_input("CapEx / revenue", 0.0, .5, .06, .005, format="%.1f") / 100
    nwc_pct = st.number_input("NWC investment / incremental revenue", -0.5, .5, .02, .005, format="%.1f") / 100
    wacc = st.number_input("WACC", .01, .5, .09, .005, format="%.1f") / 100
    tg = st.number_input("Terminal growth", -.02, .15, .025, .005, format="%.1f") / 100
    cash = st.number_input(f"Cash ({units.lower()})", 0.0, value=float((data.get("cash") or 0)/scale), step=10.0)*scale
    debt = st.number_input(f"Debt ({units.lower()})", 0.0, value=float((data.get("debt") or 0)/scale), step=10.0)*scale
    shares_def = (data.get("shares") or 15_000_000_000)/scale
    shares_input = st.number_input(f"Diluted shares ({units.lower()})", min_value=.001, value=float(shares_def), step=1.0)
    shares = shares_input * scale

growths = [start_growth + (end_growth-start_growth)*i/(horizon-1) for i in range(horizon)]
try:
    result = run_dcf(revenue*scale, margin, tax, da_pct, capex_pct, nwc_pct, growths, wacc, tg, cash, debt, shares)
except ValueError as e:
    st.error(str(e)); st.stop()

c1,c2,c3,c4 = st.columns(4)
c1.metric("Implied value / share", f"{currency} {result.value_per_share:,.2f}")
c2.metric("Enterprise value", f"{currency} {result.enterprise_value/scale:,.1f} {units.lower()}")
c3.metric("Equity value", f"{currency} {result.equity_value/scale:,.1f} {units.lower()}")
price=data.get("price")
c4.metric("Current price", f"{currency} {price:,.2f}" if price else "Load market data")
if price:
    upside=(result.value_per_share/price)-1
    st.info(f"Model implied upside / (downside): **{upside:+.1%}**. This is a model output, not a recommendation.")

tab1,tab2,tab3=st.tabs(["Overview", "Forecast detail", "Sensitivity"])
with tab1:
    left,right=st.columns([1.35,1])
    with left:
        fig=go.Figure()
        fig.add_trace(go.Bar(x=result.projections.Year,y=result.projections.Revenue/scale,name="Revenue",marker_color="#93B4F5"))
        fig.add_trace(go.Bar(x=result.projections.Year,y=result.projections.FCFF/scale,name="FCFF",marker_color="#2563EB"))
        fig.update_layout(title="Revenue and free cash flow",barmode="group",yaxis_title=units,plot_bgcolor="white",paper_bgcolor="white",legend=dict(orientation="h"))
        st.plotly_chart(fig,use_container_width=True)
    with right:
        st.subheader("Valuation bridge")
        bridge=[("PV of forecast FCFF",result.pv_forecast), ("PV of terminal value",result.pv_terminal_value), ("Cash",cash), ("Debt",-debt)]
        st.plotly_chart(go.Figure(go.Waterfall(orientation="v",measure=["relative","relative","relative","relative","total"],x=[x[0] for x in bridge]+["Equity value"],y=[x[1]/scale for x in bridge]+[result.equity_value/scale],connector={"line":{"color":"#cbd5e1"}})).update_layout(title="Equity value bridge",yaxis_title=units,plot_bgcolor="white",paper_bgcolor="white"),use_container_width=True)
        st.caption(f"Terminal value is {result.terminal_value_share:.0%} of enterprise value.")
with tab2:
    st.dataframe(result.projections.style.format({"Revenue": "{:,.1f}","Growth":"{:.1%}","EBIT":"{:,.1f}","NOPAT":"{:,.1f}","D&A":"{:,.1f}","CapEx":"{:,.1f}","Change in NWC":"{:,.1f}","FCFF":"{:,.1f}","Discount factor":"{:.3f}","PV of FCFF":"{:,.1f}"}),use_container_width=True,hide_index=True)
    st.download_button("Download forecast CSV", result.projections.to_csv(index=False), file_name=f"{ticker or 'company'}_dcf_forecast.csv", mime="text/csv")
with tab3:
    sens=sensitivity(revenue*scale,margin,tax,da_pct,capex_pct,nwc_pct,growths,wacc,tg,cash,debt,shares)
    st.caption("Implied value per share across WACC and terminal growth assumptions")
    st.dataframe(sens.style.format(lambda x:f"{currency} {x:,.2f}").background_gradient(cmap="RdYlGn"),use_container_width=True)

st.divider()
st.caption("DCF Studio provides educational valuation estimates. Market data availability and quality depend on the external provider. Validate inputs and assumptions independently.")
