import streamlit as st
import pandas as pd
from strategy import analyze_market, simulate_trailing, backtest_csv

st.set_page_config(page_title="NIFTY AI V2 | Paper Lab", layout="wide")
st.title("NIFTY AI — Version 2.0")
st.caption("విద్యాపరమైన Market Analysis & Paper Simulation | No live orders")
st.warning("ఇది rule-based prototype మాత్రమే; trained AI/ML model కాదు. Live feed, TradingView/Angel One connection లేదా broker orders లేవు. BUY CE / BUY PE అనేవి simulation labels మాత్రమే.")

st.sidebar.header("Settings")
st.sidebar.selectbox("Language / భాష", ["తెలుగు", "English"])
st.sidebar.text_input("Data timestamp (optional)", "మీరు నమోదు చేసిన సమయం")
st.info("NIFTY, CE, PE విలువలను ఒకే సమయానికి నమోదు చేయండి.")

st.subheader("1. Market inputs")
c1,c2,c3,c4 = st.columns(4)
with c1:
    nifty=st.number_input("NIFTY Spot", value=25891.25, step=0.05)
    nifty_change=st.number_input("NIFTY day change (points)", value=-259.30, step=0.05)
with c2:
    ce=st.number_input("CE Premium (₹)", value=240.0, min_value=0.0, step=0.05)
    ce_change=st.number_input("CE change (%)", value=-25.12, step=0.1)
with c3:
    pe=st.number_input("PE Premium (₹)", value=197.55, min_value=0.0, step=0.05)
    pe_change=st.number_input("PE change (%)", value=15.23, step=0.1)
with c4:
    timeframe=st.selectbox("Timeframe", ["5-minute","15-minute","1-hour"])
    expiry_days=st.number_input("Days to expiry", 0, 90, 7)

st.subheader("2. Trend, volume & OI")
a,b,c=st.columns(3)
with a:
    trend=st.selectbox("NIFTY 5m trend", ["Down","Sideways","Up"])
    nv=st.selectbox("NIFTY volume vs average", ["Higher","Normal","Lower"])
with b:
    coi=st.number_input("CE OI change (%)", value=0.0, step=1.0)
    cv=st.selectbox("CE volume vs average", ["Higher","Normal","Lower"])
with c:
    poi=st.number_input("PE OI change (%)", value=0.0, step=1.0)
    pv=st.selectbox("PE volume vs average", ["Higher","Normal","Lower"])

st.subheader("3. Support & resistance")
d1,d2,d3,d4=st.columns(4)
with d1: s1=st.number_input("Support 1", value=25880.0, step=5.0)
with d2: s2=st.number_input("Support 2", value=25860.0, step=5.0)
with d3: r1=st.number_input("Resistance 1", value=25920.0, step=5.0)
with d4: r2=st.number_input("Resistance 2", value=25960.0, step=5.0)

st.subheader("4. Indicators")
e1,e2,e3=st.columns(3)
with e1: rsi=st.number_input("RSI (5m)", 0.0, 100.0, 45.0, 0.5)
with e2: vwap=st.selectbox("NIFTY vs VWAP", ["Below","Near","Above"])
with e3: iv=st.selectbox("IV direction", ["Rising","Flat","Falling","Unknown"])

if st.button("Analyze market / విశ్లేషించు", type="primary", use_container_width=True):
    st.session_state.result=analyze_market(nifty,nifty_change,ce,ce_change,pe,pe_change,trend,nv,coi,poi,cv,pv,s1,s2,r1,r2,rsi,vwap,iv,expiry_days)

if "result" in st.session_state:
    q=st.session_state.result
    st.divider()
    st.subheader("5. Result")
    st.header({"BUY CE":"🟢 BUY CE","BUY PE":"🔴 BUY PE","HOLD":"🟡 HOLD"}[q["signal"]])
    x,y,z=st.columns(3)
    x.metric("Bullish score",f'{q["bull"]}/10')
    y.metric("Bearish score",f'{q["bear"]}/10')
    z.metric("Agreement",q["agreement"])
    st.write("**Reasons / కారణాలు**")
    for item in q["reasons"]: st.write("- "+item)
    st.caption("Score అనేది probability కాదు; profit guarantee కాదు. Conflicting inputs లేదా support/resistance దగ్గర HOLDకు ప్రాధాన్యం.")

st.divider()
st.subheader("6. ₹10 Initial SL + ₹10 step trailing stop simulator")
p1,p2,p3=st.columns(3)
with p1: entry=st.number_input("Paper entry premium (₹)", min_value=0.0, value=200.0)
with p2: sl_dist=st.number_input("Initial SL distance (₹)", min_value=0.05, value=10.0)
with p3: step=st.number_input("Trailing step (₹)", min_value=0.05, value=10.0)
path=st.text_input("Premium sequence (comma-separated)", "200,204,210,216,220,229,225,219")
if st.button("Run trailing simulation"):
    try:
        vals=[float(v.strip()) for v in path.split(",") if v.strip()]
        st.dataframe(pd.DataFrame(simulate_trailing(vals,entry,sl_dist,step)),use_container_width=True)
    except Exception as ex: st.error(str(ex))

st.divider()
st.subheader("7. Historical CSV review")
st.write("Required CSV columns: timestamp, nifty, ce_ltp, pe_ltp. Use same timestamp, same strike and same expiry for all series.")
f=st.file_uploader("Upload historical CSV",type=["csv"])
if f is not None:
    try:
        df=pd.read_csv(f); st.dataframe(df.head(10),use_container_width=True)
        if st.button("Review historical alignment"):
            summary,out=backtest_csv(df)
            st.json(summary); st.dataframe(out,use_container_width=True)
            st.download_button("Download CSV results",out.to_csv(index=False),"nifty_ai_v2_results.csv","text/csv")
    except Exception as ex: st.error(f"CSV error: {ex}")

st.caption("V2 prototype | Manual inputs + CSV | No live data / no broker integration / no real orders")
