from __future__ import annotations
import pandas as pd
from .conditional import event_mask, forward_path


def event_study_path(
    returns: pd.DataFrame,
    reference: str,
    target: str,
    threshold: float,
    direction: str,
    horizon: int,
    min_events: int = 10,
) -> pd.DataFrame:
    """Average cumulative target return by forward day after each event."""
    path = forward_path(returns[target], horizon)
    mask = event_mask(returns[reference], threshold, direction)
    event_path = path.loc[mask].dropna(how="any")
    if len(event_path) < min_events:
        return pd.DataFrame()
    rows = []
    for day in event_path.columns:
        vals = event_path[day].dropna()
        rows.append({
            "day": int(day),
            "mean_cumulative_return": float(vals.mean()),
            "median_cumulative_return": float(vals.median()),
            "n": int(vals.count()),
        })
    return pd.DataFrame(rows)
