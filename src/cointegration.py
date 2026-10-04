from __future__ import annotations
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller


def engle_granger(prices: pd.DataFrame, asset_a: str, asset_b: str) -> dict:
    df = prices[[asset_a, asset_b]].dropna()
    y = df[asset_a]
    x = sm.add_constant(df[asset_b])
    model = sm.OLS(y, x).fit()
    beta = float(model.params[asset_b])
    spread = y - beta * df[asset_b]
    adf_stat, pvalue, *_ = adfuller(spread.dropna(), autolag="AIC")
    return {"beta": beta, "adf_stat": float(adf_stat), "p_value": float(pvalue), "spread": spread, "n": len(df)}
