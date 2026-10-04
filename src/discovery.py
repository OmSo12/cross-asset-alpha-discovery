from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from .statistics import benjamini_hochberg


def _vectorized_one_setting(
    returns: pd.DataFrame,
    threshold: float,
    horizon: int,
    direction: str,
    min_obs: int,
) -> list[dict]:
    """Fast all-pairs scan for one threshold/direction/horizon setting.

    This avoids calling analyze_event once per pair. For each reference asset,
    the event mask is computed once and all target forward returns are handled
    as a NumPy matrix. This is the key scaling optimization for 500 assets.
    """
    if threshold <= 0:
        raise ValueError("threshold must be > 0")
    if horizon < 1:
        raise ValueError("horizon must be >= 1")
    if direction not in {"up", "down"}:
        raise ValueError("direction must be 'up' or 'down'")

    tickers = list(returns.columns)
    x = returns.to_numpy(dtype=float)
    n_rows, n_assets = x.shape
    if n_assets < 2:
        return []

    # Forward compounded target returns aligned to event date.
    forward = np.ones_like(x, dtype=float)
    valid_forward = np.ones_like(x, dtype=bool)
    for i in range(1, horizon + 1):
        shifted = np.roll(x, -i, axis=0)
        shifted[-i:, :] = np.nan
        valid = np.isfinite(shifted)
        valid_forward &= valid
        forward *= np.where(valid, 1.0 + shifted, 1.0)
    forward = forward - 1.0
    forward[~valid_forward] = np.nan

    baseline_mean = np.nanmean(forward, axis=0)
    rows: list[dict] = []

    for i, ref in enumerate(tickers):
        ref_series = x[:, i]
        if direction == "up":
            event = ref_series > threshold
        else:
            event = ref_series < -abs(threshold)
        event &= np.isfinite(ref_series)

        # Only rows with a valid forward target return can be used.
        for j, target in enumerate(tickers):
            if i == j:
                continue
            vals = forward[event, j]
            vals = vals[np.isfinite(vals)]
            n = len(vals)
            if n < min_obs:
                continue

            base = float(baseline_mean[j])
            edge = vals - base
            cond_mean = float(np.mean(vals))
            base_std = float(np.std(vals, ddof=1))
            se = base_std / np.sqrt(n) if n > 1 else np.nan
            ci_low = cond_mean - 1.96 * se if np.isfinite(se) else np.nan
            ci_high = cond_mean + 1.96 * se if np.isfinite(se) else np.nan

            if n > 1 and base_std > 0:
                t_stat = float(np.mean(edge) / (np.std(edge, ddof=1) / np.sqrt(n)))
                p_return = float(2.0 * stats.t.sf(abs(t_stat), n - 1))
                effect = float(np.mean(edge) / np.std(edge, ddof=1))
            else:
                t_stat = np.nan
                p_return = np.nan
                effect = np.nan

            cond_win = float(np.mean(vals > 0))
            base_win = float(np.mean(forward[:, j][np.isfinite(forward[:, j])] > 0))

            rows.append({
                "reference": ref,
                "target": target,
                "direction": direction,
                "threshold": threshold,
                "horizon": horizon,
                "n": n,
                "conditional_return": cond_mean,
                "baseline_return": base,
                "return_edge": cond_mean - base,
                "conditional_win_rate": cond_win,
                "baseline_win_rate": base_win,
                "win_rate_edge": cond_win - base_win,
                "p_return": p_return,
                "ci_low": ci_low,
                "ci_high": ci_high,
                "effect_size": effect,
            })
    return rows


def scan_pairs(
    returns: pd.DataFrame,
    thresholds=(0.02, 0.05),
    horizons=(1, 3, 5),
    directions=("up", "down"),
    min_obs=30,
) -> pd.DataFrame:
    """Scan directed relationships with a vectorized all-pairs engine."""
    rows: list[dict] = []
    for threshold in thresholds:
        for horizon in horizons:
            for direction in directions:
                rows.extend(_vectorized_one_setting(returns, threshold, int(horizon), direction, min_obs))

    out = pd.DataFrame(rows)
    if not out.empty:
        out["p_adj_bh"] = benjamini_hochberg(out["p_return"].to_numpy())
        out["fdr_significant"] = out["p_adj_bh"] < 0.05
        out = out.sort_values(["p_adj_bh", "return_edge"], ascending=[True, False])
    return out.reset_index(drop=True)
