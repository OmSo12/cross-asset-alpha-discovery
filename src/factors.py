from __future__ import annotations
import pandas as pd
import statsmodels.api as sm
from .conditional import event_mask, forward_compound


def factor_regression(returns: pd.DataFrame, target: str, factors: list[str]):
    cols = [target] + factors
    df = returns[cols].dropna()
    y = df[target]
    X = sm.add_constant(df[factors])
    return sm.OLS(y, X).fit()


def controlled_event_regression(
    returns: pd.DataFrame,
    reference: str,
    target: str,
    threshold: float,
    direction: str,
    horizon: int,
    factors: list[str],
):
    """Estimate the event coefficient after controlling for factor returns at t."""
    y = forward_compound(returns[target], horizon).rename("forward_target")
    event = event_mask(returns[reference], threshold, direction).astype(float).rename("event")
    df = pd.concat([y, event, returns[factors]], axis=1).dropna()
    if len(df) < 30 or df["event"].nunique() < 2:
        return None
    X = sm.add_constant(df[["event"] + factors])
    model = sm.OLS(df["forward_target"], X).fit(cov_type="HC3")
    return model
