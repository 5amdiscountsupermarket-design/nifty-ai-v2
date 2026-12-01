# NIFTY AI V2 — Educational Paper Lab

## Features
- NIFTY spot and daily change
- CE / PE premium and percentage change
- 5-minute trend, volume context, CE/PE OI change
- Support / resistance, RSI, VWAP and IV context
- Rule-based BUY CE / BUY PE / HOLD label with reasons and alignment scores
- ₹10 initial stop-distance and ₹10-step trailing-stop paper simulator
- CSV historical alignment review

## Run
1. Install Python 3.10+
2. Unzip this folder
3. Open terminal in this folder
4. `pip install -r requirements.txt`
5. `streamlit run app.py`

## CSV
Required columns: `timestamp,nifty,ce_ltp,pe_ltp`
All series should be from the same timestamps and same option strike/expiry.
`sample_data.csv` is illustrative synthetic data, not actual market data.

## Important limitations
- Rule-based prototype, NOT trained AI/ML.
- No live data feed, TradingView integration, Angel One SmartAPI connection, or broker orders.
- Signals are educational labels, not trade recommendations.
- CSV module checks directional alignment only; it is not a complete options strategy backtest.
- It excludes IV history, Greeks, realistic fills, bid/ask spread, brokerage, taxes, slippage and contract expiry mechanics.
- Never use it as a basis for real-money orders.
