from __future__ import annotations
import pandas as pd
from .conditional import event_mask, forward_compound


def rolling_edge(returns: pd.DataFrame, reference: str, target: str, threshold: float,
                 direction: str, horizon: int, window: int = 126) -> pd.DataFrame:
    fwd = forward_compound(returns[target], horizon)
    mask = event_mask(returns[reference], threshold, direction)
    rows = []
    for end in range(window, len(returns) + 1):
        sl = slice(end - window, end)
        ev = fwd.iloc[sl][mask.iloc[sl]].dropna()
        allr = fwd.iloc[sl].dropna()
        if len(ev) >= 10 and len(allr) >= 10:
            rows.append({"date": returns.index[end - 1], "edge": ev.mean() - allr.mean(), "n": len(ev)})
    return pd.DataFrame(rows)
