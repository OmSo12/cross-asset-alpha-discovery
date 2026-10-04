from __future__ import annotations
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st

from src.data_loader import download_prices
from src.returns import log_returns, split_train_test
from src.conditional import analyze_event
from src.event_study import event_study_path
from src.lead_lag import lead_lag
from src.stability import rolling_edge
from src.backtester import event_backtest
from src.discovery import scan_pairs
from src.cointegration import engle_granger
from src.regimes import regime_event_summary
from src.factors import controlled_event_regression
from src.validation import assert_temporal_split
from src.universe import load_sp500_universe

st.set_page_config(page_title="Cross-Asset Alpha Discovery", page_icon="📈", layout="wide")

SP500_UNIVERSE = list(load_sp500_universe())
DEFAULT_10 = SP500_UNIVERSE[:10]

@st.cache_data(ttl=3600)
def load_data(tickers, start):
    prices = download_prices(list(tickers), start)
    return prices, log_returns(prices)

@st.cache_data(ttl=3600)
def load_factors(start):
    p = download_prices(["SPY", "QQQ"], start)
    return log_returns(p)

st.title("Cross-Asset Relationship & Alpha Discovery Engine")
st.caption("Statistical relationship research • conditional events • lead-lag • stability • factors • backtesting • OOS validation")

with st.sidebar:
    st.header("Research controls")
    preset = st.selectbox("Universe size", ["10 assets", "25 assets", "50 assets", "100 assets", "150 assets", "500 assets", "Custom"], index=0)
    if preset == "10 assets":
        preset_tickers = DEFAULT_10
    elif preset == "25 assets":
        preset_tickers = SP500_UNIVERSE[:25]
    elif preset == "50 assets":
        preset_tickers = SP500_UNIVERSE[:50]
    elif preset == "100 assets":
        preset_tickers = SP500_UNIVERSE[:100]
    elif preset == "150 assets":
        preset_tickers = SP500_UNIVERSE[:150]
    elif preset == "500 assets":
        preset_tickers = SP500_UNIVERSE[:500]
    else:
        preset_tickers = DEFAULT_10
    if preset == "Custom":
        tickers = st.multiselect("Universe", SP500_UNIVERSE, default=DEFAULT_10, key="universe_custom")
    else:
        tickers = preset_tickers
        st.caption(f"{len(tickers)} securities selected automatically.")
    st.caption("Universe: current S&P 500 listed securities snapshot; 500-security mode keeps the 500 largest by supplied market cap.")
    start = st.date_input("Start date", pd.Timestamp("2019-01-01"))
    threshold_pct = st.number_input("Event threshold (%)", min_value=0.1, max_value=20.0, value=3.0, step=0.5)
    direction = st.selectbox("Event direction", ["up", "down"])
    horizon = st.number_input("Forward horizon (days)", min_value=1, max_value=10, value=1)
    run = st.button("Load / Analyze", type="primary", use_container_width=True)

if len(tickers) < 2:
    st.info("Select at least two assets.")
    st.stop()

try:
    prices, returns = load_data(tuple(tickers), str(start))
except Exception as e:
    st.error(str(e))
    st.stop()

train, test = split_train_test(returns, 0.20)
assert_temporal_split(train, test)
threshold = threshold_pct / 100

if "discovery" not in st.session_state or run:
    with st.spinner(f"Fast discovery scan: {len(tickers) * (len(tickers)-1):,} directed relationships..."):
        st.session_state.discovery = scan_pairs(
            train, thresholds=(threshold,), horizons=(int(horizon),), directions=(direction,), min_obs=20
        )
discovery = st.session_state.discovery

st.subheader("Discovery")
c1,c2,c3,c4 = st.columns(4)
c1.metric("Assets", len(returns.columns))
c2.metric("Directed pairs", len(returns.columns)*(len(returns.columns)-1))
c3.metric("Test rows held out", len(test))
c4.metric("FDR candidates", int(discovery["fdr_significant"].sum()) if not discovery.empty else 0)

if discovery.empty:
    st.warning("No relationships met the minimum observation requirement. Lower the threshold or expand the date range.")
    st.stop()

show = discovery[["reference","target","direction","threshold","horizon","n","return_edge","win_rate_edge","p_adj_bh","fdr_significant"]].copy()
show["threshold"] *= 100
show["return_edge"] *= 100
show["win_rate_edge"] *= 100
show.columns = ["Reference","Target","Direction","Threshold %","Horizon","N","Return edge %","Win-rate edge pp","BH p-value","FDR"]
st.dataframe(show, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Relationship Explorer")
st.caption("You can investigate any pair in the selected universe. The discovery table is only a shortlist; it does not limit which relationships you can analyze.")

# Manual pair selection is deliberately separate from the discovery shortlist.
# This lets the researcher inspect a hypothesis even when it did not pass the
# discovery minimum-observation filter or rank highly in the scan.
discovery_opts = [f"{r.reference} → {r.target} | {r.direction} | {r.threshold*100:.1f}% | {r.horizon}d" for r in discovery.itertuples()]
if "manual_ref" not in st.session_state or st.session_state.manual_ref not in tickers:
    st.session_state.manual_ref = tickers[0]
if "manual_target" not in st.session_state or st.session_state.manual_target not in tickers or st.session_state.manual_target == st.session_state.manual_ref:
    st.session_state.manual_target = tickers[1]

mc1, mc2 = st.columns(2)
with mc1:
    manual_ref = st.selectbox("Reference asset", tickers, key="manual_ref")
with mc2:
    manual_targets = [t for t in tickers if t != manual_ref]
    if st.session_state.manual_target not in manual_targets:
        st.session_state.manual_target = manual_targets[0]
    manual_target = st.selectbox("Target asset", manual_targets, key="manual_target")

analyze_manual = st.button("Analyze selected pair", use_container_width=True)

# Keep a discovery-selected relationship available as the default, but allow
# the manual controls above to override it.
if "active_relationship" not in st.session_state or analyze_manual:
    if analyze_manual:
        st.session_state.active_relationship = {
            "reference": manual_ref,
            "target": manual_target,
            "direction": direction,
            "threshold": threshold,
            "horizon": int(horizon),
        }
    else:
        default = discovery.iloc[0]
        st.session_state.active_relationship = {
            "reference": default.reference,
            "target": default.target,
            "direction": default.direction,
            "threshold": float(default.threshold),
            "horizon": int(default.horizon),
        }

active = st.session_state.active_relationship
ref, target = active["reference"], active["target"]
active_direction = active["direction"]
active_threshold = active["threshold"]
active_horizon = active["horizon"]

# Also provide the discovery shortlist as a quick way to jump to a scanned result.
selected = st.selectbox("Or open a discovered relationship", discovery_opts, index=0)
if st.button("Open discovered relationship", use_container_width=True):
    dr = discovery.iloc[discovery_opts.index(selected)]
    st.session_state.active_relationship = {
        "reference": dr.reference,
        "target": dr.target,
        "direction": dr.direction,
        "threshold": float(dr.threshold),
        "horizon": int(dr.horizon),
    }
    st.rerun()

res = analyze_event(train, ref, target, active_threshold, active_direction, int(active_horizon))
oos = analyze_event(test, ref, target, active_threshold, active_direction, int(active_horizon))

# BH/FDR is a discovery-stage statistic. For a manually selected pair that
# was not part of the discovery shortlist, it is intentionally shown as N/A
# rather than pretending a multiple-testing correction was applied to that
# single post-selection query.
match = discovery[(discovery["reference"] == ref) &
                  (discovery["target"] == target) &
                  (discovery["direction"] == active_direction) &
                  (np.isclose(discovery["threshold"], active_threshold)) &
                  (discovery["horizon"] == int(active_horizon))]
bh_display = f"{match.iloc[0]['p_adj_bh']:.4g}" if not match.empty else "N/A"

m = st.columns(8)
metrics = [
    ("Observations", res["n"]),
    ("Baseline return", f"{res['baseline_return']*100:.3f}%"),
    ("Conditional return", f"{res['conditional_return']*100:.3f}%"),
    ("Return edge", f"{res['return_edge']*100:.3f}%"),
    ("Win rate", f"{res['conditional_win_rate']*100:.1f}%"),
    ("Win-rate edge", f"{res['win_rate_edge']*100:.1f} pp"),
    ("BH p-value", bh_display),
    ("OOS edge", f"{oos.get('return_edge', np.nan)*100:.3f}%" if oos.get('n',0) else "N/A"),
]
for col,(label,val) in zip(m,metrics):
    col.metric(label,val)

if res["n"] < 30:
    st.warning(f"Small event sample: N={res['n']}. Treat point estimates and regime splits as exploratory; stronger inference requires more events.")
if oos.get("n", 0) < 20:
    st.warning(f"Small OOS event sample: N={oos.get('n', 0)}. OOS estimates are high-uncertainty.")

TAB1,TAB2,TAB3,TAB4,TAB5,TAB6,TAB7 = st.tabs(["Overview","Event Study","Lead-Lag","Stability","Factors / Regimes","Cointegration","Backtest / OOS"])
with TAB1:
    st.write("**Interpretation:** this is a statistical/predictive relationship, not a causal claim.")
    st.write(f"Event: **{ref} {('>' if active_direction=='up' else '<')} {active_threshold*100:.1f}%** → target: **{target}**, forward horizon: **{int(active_horizon)} day(s)**.")
    st.write(f"95% CI for conditional mean: **[{res['ci_low']*100:.3f}%, {res['ci_high']*100:.3f}%]**.")
    st.write(f"Return p-value tests whether the event return differs from the unconditional baseline return. BH/FDR is applied across the scanned hypotheses.")

with TAB2:
    ev = event_study_path(train, ref, target, active_threshold, active_direction, int(active_horizon), min_events=10)
    if ev.empty:
        st.info("Not enough complete event paths for an event-study curve.")
    else:
        fig = px.line(ev, x="day", y="mean_cumulative_return", markers=True,
                      hover_data=["median_cumulative_return","n"],
                      labels={"day":"Forward day","mean_cumulative_return":"Mean cumulative return"},
                      title=f"Average forward event study: {ref} → {target}")
        fig.update_yaxes(tickformat=".2%")
        fig.add_hline(y=0, line_dash="dot")
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Each point is the cross-event average cumulative target return at that forward day. This is not the path of one trade.")

with TAB3:
    ll = lead_lag(train, ref, target, 10)
    ll_long = ll.melt(id_vars="lag", var_name="direction", value_name="correlation")
    ll_long["direction"] = ll_long["direction"].map({
        "reference_leads_target": f"{ref} → {target}",
        "target_leads_reference": f"{target} → {ref}",
    })
    fig = px.line(ll_long, x="lag", y="correlation", color="direction", markers=True,
                  title=f"Lead-lag correlation: {ref} ↔ {target}",
                  labels={"lag":"Forward lag (days)","correlation":"Correlation","direction":"Direction"})
    fig.add_hline(y=0, line_dash="dot")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("A positive lag compares A_t with B_{t+lag}. This is predictive timing evidence, not proof of causality.")

with TAB4:
    stab = rolling_edge(train, ref, target, active_threshold, active_direction, int(active_horizon), 126)
    if stab.empty:
        st.info("Not enough events for rolling stability analysis. The implementation requires at least 10 events per 126-trading-day window.")
    else:
        fig = px.line(stab, x="date", y="edge", hover_data=["n"], title="Rolling event edge")
        fig.update_yaxes(tickformat=".2%")
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Rolling window: 126 trading days. Every plotted point has at least 10 event observations.")

with TAB5:
    st.caption("Regime comparison uses the reference asset's realized volatility as the regime benchmark. SPY/QQQ factor controls are estimated separately.")
    regime = regime_event_summary(train, ref, target, active_threshold, active_direction, int(active_horizon), ref, min_events=20)
    if regime.empty:
        st.info("No regime observations available.")
    else:
        rr = regime.copy()
        rr["return_edge"] *= 100
        rr["win_rate_edge"] *= 100
        st.dataframe(rr, use_container_width=True, hide_index=True)
        unreliable = rr.loc[~rr["reliable_sample"]]
        if not unreliable.empty:
            st.warning("One or more regime cells have fewer than 20 events. Treat those regime estimates as exploratory.")
        fig = px.bar(rr, x="regime", y="return_edge", text="n", title="Return edge by volatility regime",
                     labels={"return_edge":"Return edge (%)","regime":"Regime"})
        st.plotly_chart(fig, use_container_width=True)

    try:
        factor_returns = load_factors(str(start)).reindex(train.index)
        combined = pd.concat([train, factor_returns], axis=1)
        model = controlled_event_regression(combined, ref, target, active_threshold, active_direction, int(active_horizon), ["SPY","QQQ"])
        if model is None:
            st.info("Not enough complete observations for factor-controlled regression.")
        else:
            st.markdown("**Factor-controlled event regression**")
            fc1, fc2, fc3 = st.columns(3)
            fc1.metric("Controlled event coefficient", f"{model.params['event']*100:.3f}%")
            fc2.metric("Event p-value", f"{model.pvalues['event']:.4g}")
            fc3.metric("R²", f"{model.rsquared:.3f}")
            st.caption("The event coefficient estimates the incremental forward-return association after controlling for SPY and QQQ returns at the event date. It remains an observational regression, not a causal estimate.")
    except Exception as e:
        st.info(f"Factor-controlled regression unavailable: {e}")

with TAB6:
    try:
        cg = engle_granger(prices.loc[train.index], ref, target)
        a,b,c = st.columns(3)
        a.metric("Hedge beta", f"{cg['beta']:.3f}")
        b.metric("ADF statistic", f"{cg['adf_stat']:.3f}")
        c.metric("ADF p-value", f"{cg['p_value']:.4g}")
        st.line_chart(cg["spread"].dropna())
        st.caption("Engle-Granger is a diagnostic for a price-level relationship; a low p-value is evidence against a unit root in the estimated spread, not proof of a tradable strategy.")
    except Exception as e:
        st.info(f"Cointegration diagnostic unavailable: {e}")

with TAB7:
    bt = event_backtest(train, ref, target, active_threshold, active_direction, int(active_horizon), cost_bps=5, non_overlapping=True)
    a,b,c,d = st.columns(4)
    a.metric("Trades", bt["trades"])
    b.metric("Net mean / trade", f"{bt['net_mean']*100:.3f}%")
    c.metric("Win rate", f"{bt['win_rate']*100:.1f}%")
    d.metric("Max drawdown", f"{bt['max_drawdown']*100:.1f}%")
    if len(bt["equity"]):
        fig = px.line(x=np.arange(1, len(bt["equity"])+1), y=bt["equity"],
                      labels={"x":"Trade number","y":"Equity"}, title="Cost-adjusted event strategy equity")
        st.plotly_chart(fig, use_container_width=True)
    st.caption(f"Backtest assumptions: long target after event; {bt['cost_bps_round_trip']:.0f} bps round-trip cost; non-overlapping holding periods; training period only.")
    st.metric("Trade-level Sharpe (non-annualized)", f"{bt['trade_sharpe']:.3f}" if np.isfinite(bt['trade_sharpe']) else "N/A")
    st.write("**OOS validation:** relationship selection and BH/FDR discovery use the training period only. The held-out test period is evaluated after selection and is never used to rank the discovery table.")
