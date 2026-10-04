from __future__ import annotations
import pandas as pd
import numpy as np
from .conditional import analyze_event


def classify_volatility(returns: pd.DataFrame, benchmark: str, window: int = 20) -> pd.Series:
    vol = returns[benchmark].rolling(window).std() * np.sqrt(252)
    med = vol.median()
    return pd.Series(np.where(vol >= med, "High volatility", "Low volatility"), index=returns.index, name="vol_regime")


def regime_event_summary(
    returns: pd.DataFrame, reference: str, target: str, threshold: float,
    direction: str, horizon: int, benchmark: str, min_events: int = 20,
) -> pd.DataFrame:
    regimes = classify_volatility(returns, benchmark)
    rows = []
    for regime in regimes.dropna().unique():
        sub = returns.loc[regimes == regime]
        r = analyze_event(sub, reference, target, threshold, direction, horizon, min_obs=1)
        n = r.get("n", 0)
        rows.append({
            "regime": regime,
            "n": n,
            "return_edge": r.get("return_edge", np.nan),
            "win_rate_edge": r.get("win_rate_edge", np.nan),
            "conditional_return": r.get("conditional_return", np.nan),
            "reliable_sample": bool(n >= min_events),
        })
    return pd.DataFrame(rows)
