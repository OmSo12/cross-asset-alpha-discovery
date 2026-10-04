from __future__ import annotations
import pandas as pd
import yfinance as yf


def download_prices(tickers: list[str], start: str, end: str | None = None) -> pd.DataFrame:
    """Download adjusted close prices. Raises a clear error if no usable data arrives."""
    data = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    if data.empty:
        raise ValueError("No price data returned. Check tickers, dates, and internet access.")
    if isinstance(data.columns, pd.MultiIndex):
        if "Close" in data.columns.get_level_values(0):
            prices = data["Close"].copy()
        else:
            prices = data.xs(data.columns.levels[0][0], axis=1, level=0).copy()
    else:
        prices = data[["Close"]].rename(columns={"Close": tickers[0]})
    prices = prices.dropna(how="all").sort_index()
    prices.columns = [str(c).upper() for c in prices.columns]
    return prices.dropna(axis=1, how="all")
