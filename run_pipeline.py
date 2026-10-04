from __future__ import annotations
import os
import pandas as pd
from src.data_loader import download_prices
from src.returns import log_returns, split_train_test
from src.discovery import scan_pairs
from src.validation import assert_temporal_split
from src.universe import load_sp500_universe

TICKERS = list(load_sp500_universe())
START = "2019-01-01"

if __name__ == "__main__":
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("results", exist_ok=True)
    prices = download_prices(TICKERS, START)
    returns = log_returns(prices)
    train, test = split_train_test(returns, 0.20)
    assert_temporal_split(train, test)
    prices.to_csv("data/processed/prices.csv")
    returns.to_csv("data/processed/returns.csv")
    discovery = scan_pairs(train, thresholds=(0.02, 0.05), horizons=(1, 3, 5), directions=("up", "down"), min_obs=30)
    discovery.to_csv("results/discovery_train.csv", index=False)
    print(f"Downloaded {len(prices.columns)} assets and {len(prices)} price rows.")
    print(f"Train rows: {len(train)}, test rows held out: {len(test)}")
    print(f"Directed hypotheses tested: {len(discovery):,} after the minimum-observation filter.")
    print(discovery.head(15).to_string(index=False))
