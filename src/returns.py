from __future__ import annotations
import numpy as np
import pandas as pd


def log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return np.log(prices / prices.shift(1)).dropna(how="all")


def split_train_test(df: pd.DataFrame, test_fraction: float = 0.20):
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1")
    cut = int(len(df) * (1 - test_fraction))
    return df.iloc[:cut].copy(), df.iloc[cut:].copy()
