import numpy as np
import pandas as pd
from src.conditional import analyze_event, forward_compound
from src.statistics import benjamini_hochberg
from src.backtester import event_backtest
from src.validation import assert_temporal_split
from src.discovery import scan_pairs


def test_bh_bounds():
    out = benjamini_hochberg([0.001, 0.02, 0.5])
    assert np.all((out >= 0) & (out <= 1))


def test_event_analysis():
    idx = pd.date_range("2020-01-01", periods=100, freq="D")
    rng = np.random.default_rng(1)
    ref = rng.normal(0, .01, 100)
    target = np.roll(ref, -1) * .5 + rng.normal(0, .005, 100)
    df = pd.DataFrame({"A":ref, "B":target}, index=idx)
    r = analyze_event(df, "A", "B", .01, "up", 1, min_obs=1)
    assert r["n"] > 0
    assert np.isfinite(r["conditional_return"])
    assert np.isfinite(r["p_return_edge"])


def test_forward_alignment_no_lookahead():
    s = pd.Series([0.0, 0.1, 0.2, 0.3], index=pd.date_range("2020-01-01", periods=4))
    out = forward_compound(s, 1)
    assert np.isclose(out.iloc[0], 0.1)
    assert np.isnan(out.iloc[-1])


def test_backtest_non_overlapping_reduces_consecutive_signals():
    idx = pd.date_range("2020-01-01", periods=20, freq="D")
    ref = np.array([0.1, 0.1] * 10)
    target = np.full(20, 0.01)
    df = pd.DataFrame({"A": ref, "B": target}, index=idx)
    bt = event_backtest(df, "A", "B", .05, "up", 2, cost_bps=0, non_overlapping=True)
    assert bt["trades"] < bt["candidate_signals"]


def test_temporal_split_validation():
    idx = pd.date_range("2020-01-01", periods=10, freq="D")
    train = pd.DataFrame({"x": range(6)}, index=idx[:6])
    test = pd.DataFrame({"x": range(4)}, index=idx[6:])
    assert_temporal_split(train, test)


def test_vectorized_discovery_pair_count():
    idx = pd.date_range("2020-01-01", periods=120, freq="D")
    rng = np.random.default_rng(4)
    df = pd.DataFrame(rng.normal(0, 0.03, (120, 4)), index=idx, columns=list("ABCD"))
    out = scan_pairs(df, thresholds=(0.02,), horizons=(1,), directions=("up",), min_obs=1)
    assert len(out) == 12
    assert set(out["reference"]).isdisjoint(set())


def test_share_class_symbol_normalization():
    from src.universe import normalize_yahoo_symbol
    assert normalize_yahoo_symbol("BRK/B") == "BRK-B"
    assert normalize_yahoo_symbol("bf/b") == "BF-B"


def test_universe_symbol_normalization():
    from src.universe import normalize_yahoo_symbol
    assert normalize_yahoo_symbol("BRK/B") == "BRK-B"
    assert normalize_yahoo_symbol(" aapl ") == "AAPL"
