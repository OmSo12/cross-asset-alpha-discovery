from __future__ import annotations
import numpy as np
import pandas as pd
from .conditional import event_mask, forward_compound


def event_backtest(
    returns: pd.DataFrame,
    reference: str,
    target: str,
    threshold: float,
    direction: str = "up",
    horizon: int = 1,
    cost_bps: float = 5.0,
    non_overlapping: bool = True,
):
    """Long-target event strategy with explicit entry/exit cost assumptions.

    The signal is known at date t from the reference return at t; the target
    position earns t+1 through t+h. With non_overlapping=True, a new signal is
    ignored until the prior holding period has ended, avoiding overlapping
    trades being counted as independent positions.
    """
    event = event_mask(returns[reference], threshold, direction)
    fwd = forward_compound(returns[target], horizon)
    candidates = fwd[event].dropna().copy()

    if non_overlapping and len(candidates):
        chosen_dates = []
        last_exit = None
        for dt in candidates.index:
            if last_exit is None or dt > last_exit:
                chosen_dates.append(dt)
                pos = returns.index.get_loc(dt)
                exit_pos = min(pos + horizon, len(returns.index) - 1)
                last_exit = returns.index[exit_pos]
        trade = candidates.loc[chosen_dates]
    else:
        trade = candidates

    net = trade - 2 * cost_bps / 10000
    equity = (1 + net).cumprod()
    peak = equity.cummax()
    dd = equity / peak - 1
    std = net.std(ddof=1)
    trade_sharpe = float(net.mean() / std) if len(net) > 1 and std > 0 else np.nan
    return {
        "trades": len(net),
        "candidate_signals": len(candidates),
        "gross_mean": float(trade.mean()) if len(trade) else np.nan,
        "net_mean": float(net.mean()) if len(net) else np.nan,
        "win_rate": float((net > 0).mean()) if len(net) else np.nan,
        "max_drawdown": float(dd.min()) if len(dd) else np.nan,
        "trade_sharpe": trade_sharpe,
        "equity": equity,
        "trade_returns": net,
        "trade_dates": net.index,
        "cost_bps_round_trip": float(2 * cost_bps),
        "non_overlapping": non_overlapping,
    }
