# Cross-Asset Relationship & Alpha Discovery Engine

A quantitative research system for discovering and validating statistical relationships across assets.

## Research question
Can historical cross-asset relationships provide statistically significant and economically meaningful information about future returns, and under what conditions do those relationships persist?

## What it does
- Daily adjusted-price data and log returns
- Parameterized event thresholds, directions, and forward horizons
- Conditional probability / expected return
- Return edge and win-rate edge relative to unconditional baselines
- Confidence intervals and effect size
- Incremental hypothesis testing against the unconditional baseline
- Benjamini-Hochberg false-discovery-rate control
- Automated directed-pair discovery
- Bidirectional lead-lag analysis
- Rolling stability with minimum-sample safeguards
- Forward event-study curves
- Volatility-regime conditioning
- SPY/QQQ factor-controlled event regression
- Engle-Granger cointegration diagnostics
- Cost-adjusted, non-overlapping event backtesting
- Train/test out-of-sample validation
- Interactive Streamlit explorer

## Research hygiene
- Train/test split is chronological and locked before discovery.
- Discovery ranks relationships using training data only.
- The held-out test set is evaluated only after a relationship is selected.
- Incremental p-values compare event outcomes against the unconditional baseline rather than simply testing whether returns differ from zero.
- Multiple testing is addressed with BH/FDR correction.
- Minimum sample sizes and small-regime warnings are displayed.
- Backtests explicitly state transaction costs and non-overlapping holding assumptions.
- No causal claims are inferred from predictive/statistical relationships.
- Raw/generated datasets are excluded from GitHub by default.

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python -m pytest
python run_pipeline.py
streamlit run dashboard/app.py
```

The first run downloads market data using yfinance, so internet access is required. The S&P 500 universe loader uses requests + certifi for verified HTTPS downloads, including on macOS Python installations that do not expose a usable system CA bundle to urllib.

## Universe
The dashboard supports 10 / 25 / 50 / 100-asset presets plus a custom universe. Start small for development and scale after methodology checks pass.

## Important limitations
Results depend on the selected universe, sample period, data quality, transaction-cost assumptions, and research design. Daily data does not represent intraday or order-book microstructure. Statistical significance does not imply economic significance or future profitability.


## 500-security discovery mode

The dashboard can scan a 500-security universe sourced from a current S&P 500 listed-securities snapshot. The source may contain more than 500 listed securities because some index constituents have multiple share classes; the app keeps the 500 largest securities by the source's supplied market capitalization. Yahoo Finance symbols are normalized for common share-class notation (for example `BRK/B` -> `BRK-B`).

For 500 securities, the engine evaluates 500 × 499 = 249,500 directed relationships for a single threshold/direction/horizon setting. Discovery is vectorized across target assets rather than calling the single-pair analysis function 249,500 times. Deep analyses such as event studies, lead-lag, regimes, cointegration, and backtests remain on-demand for the selected relationship.

The universe source is the public daily-updated S&P 500 ticker snapshot described at https://github.com/zyhe16/top-us-stock-tickers. Because the universe is current rather than point-in-time, historical research using the present-day constituent set can have survivorship bias; this limitation is documented and should be addressed with point-in-time constituents for a future rigorous study.
