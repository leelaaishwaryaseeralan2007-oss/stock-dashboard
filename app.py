"""
Real-Time Stock Market Dashboard
Built with Streamlit, yfinance, Pandas and Plotly.
Run locally with:  streamlit run app.py
"""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf
from plotly.subplots import make_subplots

# ---------------------------------------------------------------
# 1. PAGE SETUP
# ---------------------------------------------------------------
st.set_page_config(page_title="Stock Dashboard", page_icon="📈", layout="wide")
st.title("📈 Real-Time Stock Market Dashboard")
st.caption("Live data from Yahoo Finance via yfinance. Data refreshes every 60 seconds.")

# ---------------------------------------------------------------
# 2. SIDEBAR CONTROLS (user input)
# ---------------------------------------------------------------
st.sidebar.header("Settings")

ticker = st.sidebar.text_input("Ticker symbol", "AAPL").upper().strip()
st.sidebar.caption("Indian stocks: add .NS for NSE, e.g. RELIANCE.NS, TCS.NS, INFY.NS")

period = st.sidebar.selectbox(
    "Time period", ["1d", "5d", "1mo", "6mo", "1y", "5y"], index=3
)

# Each period gets a sensible candle size (interval)
INTERVALS = {"1d": "5m", "5d": "15m", "1mo": "1h", "6mo": "1d", "1y": "1d", "5y": "1wk"}
interval = INTERVALS[period]

show_sma = st.sidebar.checkbox("Moving averages (SMA 20 / 50)", value=True)
show_rsi = st.sidebar.checkbox("RSI (14)", value=True)

if st.sidebar.button("🔄 Refresh now"):
    st.cache_data.clear()  # throw away cached data so fresh data is fetched


# ---------------------------------------------------------------
# 3. DATA LOADING (cached so we don't hit Yahoo on every click)
# ---------------------------------------------------------------
@st.cache_data(ttl=60)  # keep the result for 60 seconds
def load_prices(symbol: str, period: str, interval: str) -> pd.DataFrame:
    return yf.Ticker(symbol).history(period=period, interval=interval)


@st.cache_data(ttl=3600)  # company info changes rarely, keep it 1 hour
def load_info(symbol: str) -> dict:
    try:
        return yf.Ticker(symbol).info or {}
    except Exception:
        return {}


# ---------------------------------------------------------------
# 4. FINANCIAL INDICATORS
# ---------------------------------------------------------------
def compute_rsi(close: pd.Series, window: int = 14) -> pd.Series:
    """Relative Strength Index: above 70 = overbought, below 30 = oversold."""
    delta = close.diff()                         # price change from previous candle
    gain = delta.clip(lower=0).rolling(window).mean()   # average up-moves
    loss = -delta.clip(upper=0).rolling(window).mean()  # average down-moves
    rs = gain / loss
    return 100 - (100 / (1 + rs))


df = load_prices(ticker, period, interval)

if df.empty:
    st.error(f"No data found for '{ticker}'. Check the symbol and try again.")
    st.stop()

df["SMA20"] = df["Close"].rolling(20).mean()
df["SMA50"] = df["Close"].rolling(50).mean()
df["RSI"] = compute_rsi(df["Close"])

# ---------------------------------------------------------------
# 5. KEY METRICS ROW
# ---------------------------------------------------------------
info = load_info(ticker)
name = info.get("longName", ticker)
currency = info.get("currency", "")

st.subheader(f"{name} ({ticker})")

last_price = df["Close"].iloc[-1]
first_price = df["Close"].iloc[0]
change = last_price - first_price
change_pct = change / first_price * 100

c1, c2, c3, c4 = st.columns(4)
c1.metric("Last price", f"{last_price:,.2f} {currency}", f"{change:+,.2f} ({change_pct:+.2f}%)")
c2.metric("Period high", f"{df['High'].max():,.2f}")
c3.metric("Period low", f"{df['Low'].min():,.2f}")
c4.metric("Volume (last candle)", f"{int(df['Volume'].iloc[-1]):,}")


def fmt_big(n):
    """Turn 2500000000000 into 2.50T, etc."""
    if not isinstance(n, (int, float)):
        return "—"
    for unit, size in (("T", 1e12), ("B", 1e9), ("M", 1e6)):
        if abs(n) >= size:
            return f"{n / size:.2f}{unit}"
    return f"{n:,.0f}"


def fmt_num(n):
    return f"{n:,.2f}" if isinstance(n, (int, float)) else "—"


d1, d2, d3, d4 = st.columns(4)
d1.metric("Market cap", fmt_big(info.get("marketCap")))
d2.metric("P/E ratio", fmt_num(info.get("trailingPE")))
d3.metric("52-week high", fmt_num(info.get("fiftyTwoWeekHigh")))
d4.metric("52-week low", fmt_num(info.get("fiftyTwoWeekLow")))

# ---------------------------------------------------------------
# 6. CHARTS (candlestick + volume + optional RSI)
# ---------------------------------------------------------------
rows = 3 if show_rsi else 2
heights = [0.6, 0.2, 0.2] if show_rsi else [0.75, 0.25]
fig = make_subplots(
    rows=rows, cols=1, shared_xaxes=True,
    vertical_spacing=0.03, row_heights=heights,
)

# Row 1: candlestick price chart
fig.add_trace(
    go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"], name="Price",
    ),
    row=1, col=1,
)
if show_sma:
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA20"], name="SMA 20", line=dict(width=1.5)), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA50"], name="SMA 50", line=dict(width=1.5)), row=1, col=1)

# Row 2: volume bars
fig.add_trace(go.Bar(x=df.index, y=df["Volume"], name="Volume", marker_color="#7f8c8d"), row=2, col=1)

# Row 3: RSI with 70/30 guide lines
if show_rsi:
    fig.add_trace(go.Scatter(x=df.index, y=df["RSI"], name="RSI", line=dict(color="#8e44ad")), row=3, col=1)
    fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)

fig.update_layout(height=750, xaxis_rangeslider_visible=False, legend=dict(orientation="h", y=1.02))
st.plotly_chart(fig, use_container_width=True)

# Quick plain-English reading of the indicators
latest_rsi = df["RSI"].iloc[-1]
if pd.notna(latest_rsi):
    if latest_rsi > 70:
        st.warning(f"RSI is {latest_rsi:.1f}: the stock looks overbought.")
    elif latest_rsi < 30:
        st.success(f"RSI is {latest_rsi:.1f}: the stock looks oversold.")
    else:
        st.info(f"RSI is {latest_rsi:.1f}: neutral zone.")

# ---------------------------------------------------------------
# 7. RAW DATA + CSV DOWNLOAD
# ---------------------------------------------------------------
with st.expander("Show raw data"):
    st.dataframe(df.tail(100), use_container_width=True)
    st.download_button(
        "Download CSV", df.to_csv().encode("utf-8"),
        file_name=f"{ticker}_{period}.csv", mime="text/csv",
    )

st.caption("For learning purposes only, not financial advice.")
