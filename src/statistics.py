from __future__ import annotations
import numpy as np
from scipy import stats


def effect_size(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 2 or np.std(x, ddof=1) == 0:
        return np.nan
    return float(np.mean(x) / np.std(x, ddof=1))


def benjamini_hochberg(p_values):
    p = np.asarray(p_values, dtype=float)
    out = np.full(len(p), np.nan)
    valid = np.isfinite(p)
    idx = np.where(valid)[0]
    if len(idx) == 0:
        return out
    order = idx[np.argsort(p[idx])]
    ranked = p[order] * len(order) / np.arange(1, len(order) + 1)
    adjusted = np.minimum.accumulate(ranked[::-1])[::-1]
    out[order] = np.clip(adjusted, 0, 1)
    return out
