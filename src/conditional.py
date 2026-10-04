from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import stats


def forward_compound(return_series: pd.Series, horizon: int) -> pd.Series:
    """Return t+1 ... t+h compounded forward return aligned to event date t."""
    if horizon < 1:
        raise ValueError("horizon must be >= 1")
    parts = [(1 + return_series).shift(-i) for i in range(1, horizon + 1)]
    return pd.concat(parts, axis=1).prod(axis=1, min_count=horizon) - 1


def forward_path(return_series: pd.Series, horizon: int) -> pd.DataFrame:
    """Return forward cumulative paths for each event date, aligned on the event date."""
    if horizon < 1:
        raise ValueError("horizon must be >= 1")
    cols = {}
    for i in range(1, horizon + 1):
        cols[i] = return_series.shift(-i)
    daily = pd.DataFrame(cols)
    return (1 + daily).cumprod(axis=1) - 1


def event_mask(reference: pd.Series, threshold: float, direction: str) -> pd.Series:
    if threshold <= 0:
        raise ValueError("threshold must be > 0")
    if direction == "up":
        return reference > threshold
    if direction == "down":
        return reference < -abs(threshold)
    raise ValueError("direction must be 'up' or 'down'")


def analyze_event(
    returns: pd.DataFrame,
    reference: str,
    target: str,
    threshold: float,
    direction: str = "up",
    horizon: int = 1,
    min_obs: int = 30,
) -> dict:
    """Measure incremental forward-return information after a reference event.

    The primary return p-value tests the event return against the unconditional
    baseline return, not against zero. This matches the research question:
    whether the event adds information beyond the asset's ordinary return.
    """
    if reference not in returns or target not in returns:
        raise KeyError("reference and target must exist in returns")
    forward = forward_compound(returns[target], horizon)
    mask = event_mask(returns[reference], threshold, direction)
    event_ret = forward[mask].dropna()
    baseline = forward.dropna()
    n = len(event_ret)
    if n == 0:
        return {"n": 0, "error": "No event observations."}

    cond_mean = float(event_ret.mean())
    base_mean = float(baseline.mean())
    cond_win = float((event_ret > 0).mean())
    base_win = float((baseline > 0).mean())
    edge_sample = event_ret - base_mean

    se = float(event_ret.std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan
    ci_low, ci_high = (
        cond_mean - 1.96 * se,
        cond_mean + 1.96 * se,
    ) if np.isfinite(se) else (np.nan, np.nan)

    # Incremental-alpha tests: event returns versus the unconditional baseline.
    t_stat, p_return_edge = (
        stats.ttest_1samp(edge_sample, 0.0) if n > 1 else (np.nan, np.nan)
    )
    successes = int((event_ret > 0).sum())
    p_win_edge = (
        stats.binomtest(successes, n, p=base_win, alternative="two-sided").pvalue
        if 0 < base_win < 1 else np.nan
    )
    # Retain p_return as a compatibility alias, but it is now the edge test.
    return {
        "n": n,
        "conditional_return": cond_mean,
        "baseline_return": base_mean,
        "return_edge": cond_mean - base_mean,
        "conditional_win_rate": cond_win,
        "baseline_win_rate": base_win,
        "win_rate_edge": cond_win - base_win,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "p_return": float(p_return_edge),
        "p_return_edge": float(p_return_edge),
        "p_win": float(p_win_edge),
        "p_win_edge": float(p_win_edge),
        "t_stat": float(t_stat),
        "effect_size": float(edge_sample.mean() / edge_sample.std(ddof=1)) if n > 1 and edge_sample.std(ddof=1) > 0 else np.nan,
        "event_returns": event_ret,
        "event_dates": event_ret.index,
    }
