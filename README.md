# 📈 Real-Time Stock Market Dashboard

A web dashboard that tracks and visualizes live stock market data, built during my internship at codec technologies .

**Live demo:** https://stock-dashboard-svft5mrxezwwzakhdubap7.streamlit.app/

## Features
- Search any stock by ticker (US stocks like `AAPL`, Indian stocks like `RELIANCE.NS`)
- Interactive candlestick chart with volume
- Technical indicators: SMA 20, SMA 50 and RSI (14)
- Key metrics: last price, change %, period high/low, market cap, P/E, 52-week range
- Auto-refreshing data (cached for 60 seconds) plus a manual refresh button
- Raw data table with CSV download

## Tech Stack
- **Python**
- **Streamlit**: web interface
- **yfinance**: live market data from Yahoo Finance
- **Pandas**: data processing and indicator calculations
- **Plotly**: interactive charts

## Run Locally
```bash
git clone https://github.com/leelaaishwaryaseeralan2007-oss/stock-dashboard.git
cd stock-dashboard
pip install -r requirements.txt
streamlit run app.py
```
Then open http://localhost:8501 in your browser.

## How the Indicators Work
- **SMA (Simple Moving Average):** the average closing price over the last N candles. It smooths out noise to show the trend.
- **RSI (Relative Strength Index):** compares average gains to average losses over 14 candles. Above 70 suggests overbought, below 30 suggests oversold.





## Disclaimer
For educational purposes only. Not financial advice.
