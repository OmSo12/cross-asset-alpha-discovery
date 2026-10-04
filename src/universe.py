from __future__ import annotations

from functools import lru_cache
from io import BytesIO

import certifi
import pandas as pd
import requests

SP500_URL = "https://raw.githubusercontent.com/zyhe16/top-us-stock-tickers/main/tickers/sp500.csv"


def normalize_yahoo_symbol(symbol: str) -> str:
    """Normalize common share-class symbols for Yahoo Finance."""
    return str(symbol).strip().upper().replace("/", "-")


def _download_csv(url: str) -> pd.DataFrame:
    """Download a CSV using certifi's CA bundle.

    macOS installations of the official Python framework can lack a usable
    system CA bundle for urllib/pandas, which causes CERTIFICATE_VERIFY_FAILED
    when pandas.read_csv() is given an HTTPS URL directly.  Using requests with
    certifi keeps TLS verification enabled while avoiding that platform issue.
    """
    response = requests.get(
        url,
        timeout=30,
        headers={"User-Agent": "cross-asset-alpha/1.0"},
        verify=certifi.where(),
    )
    response.raise_for_status()
    return pd.read_csv(BytesIO(response.content), keep_default_na=False)


@lru_cache(maxsize=1)
def load_sp500_universe() -> tuple[str, ...]:
    """Load the current S&P 500 listed-securities snapshot.

    The public snapshot can contain >500 listed securities because some index
    constituents have multiple share classes. We sort by the supplied market
    cap and keep the 500 largest listed securities for the project's 500-stock
    research universe.
    """
    try:
        df = _download_csv(SP500_URL)
    except requests.exceptions.SSLError as exc:
        raise RuntimeError(
            "Could not load the S&P 500 universe because the HTTPS certificate "
            "could not be verified. The project now uses certifi for TLS; "
            "run `pip install -r requirements.txt` in the project's .venv and "
            "restart Streamlit."
        ) from exc
    except requests.RequestException as exc:
        raise RuntimeError(
            f"Could not download the S&P 500 universe: {exc}. "
            "Check your internet connection and try again."
        ) from exc

    required = {"symbol", "marketCap"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"S&P 500 universe source is missing columns: {sorted(missing)}")

    df["marketCap"] = pd.to_numeric(df["marketCap"], errors="coerce")
    df = df.dropna(subset=["symbol", "marketCap"]).copy()
    df["symbol"] = df["symbol"].map(normalize_yahoo_symbol)
    df = df.drop_duplicates("symbol").sort_values("marketCap", ascending=False)

    tickers = tuple(df.head(500)["symbol"])
    if len(tickers) < 500:
        raise ValueError(f"Expected at least 500 S&P 500 securities, found {len(tickers)}")
    return tickers
