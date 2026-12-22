# Cross-Asset Relationship & Alpha Discovery Engine

A Python research pipeline for screening directed relationships between asset returns, applying multiple-testing control, and investigating selected relationships with additional statistical and backtesting tools.

> **Research prototype.** The recorded baseline produced no Benjamini–Hochberg FDR-significant hypotheses. It does not establish a predictive trading edge, causal relationship, or profitable strategy.

## Research question

Can an unusually large move in one asset contain information about the subsequent returns of another asset, relative to that target asset's unconditional return baseline? If so, does the relationship survive multiple-hypothesis correction and further validation?

## Research workflow and architecture

1. **Universe construction — `src/universe.py`:** loads a current S&P 500 listed-security snapshot and normalizes symbols.
2. **Market data — `src/data_loader.py`:** downloads auto-adjusted daily prices using yfinance, beginning 2019-01-01 in the default pipeline.
3. **Return construction and split — `src/returns.py`:** computes log returns and creates a chronological 80% training / 20% held-out split. The temporal ordering is checked by `src/validation.py`.
4. **Directed-pair discovery — `src/discovery.py`:** vectorized scan across reference/target assets, event thresholds, directions and forward horizons. The default pipeline uses thresholds 2% and 5%, horizons 1, 3 and 5 trading observations, both up/down directions, and a minimum of 30 observations.
5. **Inference — `src/statistics.py` and `src/discovery.py`:** computes conditional and unconditional return statistics, return/win-rate edges, confidence intervals, effect sizes, raw p-values and Benjamini–Hochberg adjusted p-values.
6. **Further analysis — `src/event_study.py`, `src/lead_lag.py`, `src/regimes.py`, `src/stability.py`, `src/cointegration.py`, `src/factors.py`, and `src/backtester.py`:** provide follow-up diagnostics for selected relationships.
7. **Exploration — `dashboard/app.py`:** Streamlit interface for interactive analysis.

The all-pairs discovery engine vectorizes target-asset calculations for each reference asset rather than repeatedly invoking a single-pair routine.

## Data sources and sample construction

- **Prices:** daily auto-adjusted price data downloaded from Yahoo Finance through `yfinance`.
- **Universe:** current S&P 500 listed-security snapshot from [zyhe16/top-us-stock-tickers](https://github.com/zyhe16/top-us-stock-tickers). The source can contain multiple share classes; the project selects the 500 largest securities using the supplied market-capitalization field and normalizes common Yahoo Finance share-class symbols.
- **Default start date:** 2019-01-01; the pipeline does not set a fixed end date.
- **Frequency:** daily observations. This is not intraday or order-book data.
- **Split:** chronological 80% training / 20% held-out. The baseline discovery scan is run on training returns.

The universe source is current rather than point-in-time. Historical use of today's constituents can introduce survivorship bias. Yahoo Finance data and the universe snapshot can change, so a fresh run may not reproduce the exact recorded baseline.

## Reproduce locally

Requires Python 3.10+ (use a compatible Python version), internet access for the market-data and universe downloads, and the packages in `requirements.txt`.

```bash
git clone https://github.com/OmSo12/cross-asset-alpha-discovery.git
cd cross-asset-alpha-discovery

python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt

python -m pytest
python run_pipeline.py
streamlit run dashboard/app.py
```

The pipeline writes downloaded prices and returns under `data/processed/` and the training discovery table to `results/discovery_train.csv`. These generated data files are not committed by default. The default pipeline performs discovery on the training set; do not describe the held-out period as a successful out-of-sample result unless a separate, verified evaluation has been run.

## Recorded baseline audit

The following figures are from the documented 500-asset baseline audit, not a promise that a fresh live-data run will return identical counts.

| Metric | Recorded result |
|---|---:|
| Assets in the audited universe | 500 |
| Candidate hypothesis rows | 1,923,594 |
| Raw p-values below 0.05 | 73,456 |
| Raw p-values below 0.01 | 11,626 |
| BH-adjusted hypotheses at FDR 5% | **0** |
| Baseline unit tests | 8 / 8 passed |

**Interpretation:** many candidates had small unadjusted p-values, but none survived the Benjamini–Hochberg correction at a 5% false-discovery-rate threshold. The audit therefore found no FDR-significant relationship in this baseline.

## Statistical assumptions and research hygiene

- Discovery is performed on training data after a chronological split.
- The Benjamini–Hochberg procedure is applied across the generated discovery hypotheses at a 5% FDR threshold.
- The discovery test compares event-conditioned target returns with the target's unconditional forward-return baseline.
- Forward-return windows can overlap. The ordinary one-sample t-test used in the baseline may therefore face dependence that weakens its nominal p-values and confidence intervals.
- The current constituent universe is not point-in-time and may introduce survivorship bias.
- A statistically significant result would not by itself establish economic significance, causality, or tradability.
- Transaction costs, spread, slippage, market impact, turnover and capacity must be evaluated before any net-performance claim.
- The recorded baseline did not establish FDR-significant relationships or out-of-sample predictive performance.

## Limitations

See [docs/limitations.md](docs/limitations.md) for the detailed limitations register, including historical coverage, regime dependence, transaction costs, multiple testing, held-out validation and generalisability.

## References

- [Yahoo Finance](https://finance.yahoo.com/) — daily adjusted-price data accessed through [yfinance](https://github.com/ranaroussi/yfinance).
- [S&P 500 ticker snapshot](https://github.com/zyhe16/top-us-stock-tickers) — current listed-security universe source.
- Benjamini, Y. and Hochberg, Y. (1995). *Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing*. Journal of the Royal Statistical Society: Series B, 57(1), 289–300.


## Research note and figure catalog

- [Alpha Discovery research note](docs/alpha_research_note.md) — research question, methodology, statistical audit, null result, limitations and reproduction.
- [Research figure catalog](docs/figure_catalog.md) — describes the generated baseline figures and explains which requested comparisons are not supported by the recorded evidence.
- Baseline PNGs are stored in `figures/`. The catalog distinguishes descriptive training-scan visualizations from confirmatory OOS evidence.

## License

No license has been applied to this repository. Unless a license is added, the repository remains all rights reserved by default; public availability does not itself grant permission to reuse the code.
