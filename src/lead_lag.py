from __future__ import annotations
import pandas as pd


def lead_lag(returns: pd.DataFrame, reference: str, target: str, max_lag: int = 10) -> pd.DataFrame:
    """Correlation of A_t with B_{t+lag}, plus the reverse direction."""
    rows = []
    for lag in range(0, max_lag + 1):
        a_leads_b = returns[reference].corr(returns[target].shift(-lag))
        b_leads_a = returns[target].corr(returns[reference].shift(-lag))
        rows.append({
            "lag": lag,
            "reference_leads_target": a_leads_b,
            "target_leads_reference": b_leads_a,
        })
    return pd.DataFrame(rows)
