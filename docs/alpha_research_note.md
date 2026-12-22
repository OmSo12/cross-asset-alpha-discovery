# Alpha Discovery Engine — Research Note

## Abstract

This study evaluates whether historical cross-asset relationships contain statistically significant information about subsequent returns. The recorded baseline discovery pipeline tested 1,923,594 hypotheses across asset pairs, directions, event thresholds and forward-return horizons. No candidate survived Benjamini–Hochberg false-discovery-rate (FDR) correction at q < 0.05. This is a negative baseline finding for the tested configuration; it does not establish that cross-asset relationships never contain predictive information.

## 1. Research Question

Can historical relationships between assets identify statistically significant information about future returns, relative to an unconditional target-return baseline, after controlling for multiple hypothesis testing?

The objective is statistical discovery and validation, not a claim of a profitable trading strategy or a causal relationship.

## 2. Data and Methodology

The engine uses historical adjusted-price data to construct daily returns and evaluate directed relationships between reference and target assets.

The recorded baseline dataset covers 2021-01-03 through 2026-12-18 and contains 2,002 return observations. The discovery configuration covered:

- 500 assets in the research universe.
- 1,923,594 generated hypothesis rows.
- Upward and downward event directions.
- Event thresholds of 0.02 and 0.05.
- Forward horizons of 1, 3 and 5 observations.
- A minimum of 30 observations per hypothesis.

The pipeline uses a chronological 80% training / 20% held-out split. Candidate discovery is performed on training data. The held-out set is reserved for confirmatory evaluation only after a candidate is selected. Since no candidate passed training-set FDR, no candidate was advanced to confirmatory out-of-sample validation in this baseline.

## 3. Statistical Validation

The pipeline applies the Benjamini–Hochberg procedure to control the false discovery rate across generated discovery rows, using q < 0.05.

Recorded baseline audit:

| Metric | Result |
|---|---:|
| Hypotheses tested | 1,923,594 |
| Raw p-values below 0.05 | 73,456 |
| Raw p-values below 0.01 | 11,626 |
| BH-FDR survivors at q < 0.05 | **0** |
| Candidates eligible for confirmatory OOS validation | **0** |
| Baseline automated tests | 8 passed, 0 failed |

The ordinary one-sample t-test used for the baseline return comparison assumes independent observations. Forward-return windows can overlap, so this assumption may be violated and nominal p-values or confidence intervals may be unreliable. The results should be treated as exploratory until dependence-aware inference is implemented and validated.

## 4. Results

No candidate survived multiple-testing correction. Consequently, no candidate was advanced to confirmatory out-of-sample validation.

The five largest absolute training effect sizes were:

| Reference | Target | Direction | Horizon | n | Effect size | Adjusted p-value |
|---|---|---|---:|---:|---:|---:|
| HPQ | VRTX | Down | 1 | 38 | 0.85442435 | 0.999997 |
| KIM | VEEV | Up | 5 | 31 | 0.83742400 | 0.999997 |
| KIM | DDOG | Up | 5 | 31 | 0.82838000 | 0.999997 |
| SNPS | AVGO | Down | 1 | 30 | 0.79141600 | 0.999997 |
| KIM | OKTA | Up | 3 | 31 | 0.75404900 | 0.999997 |

These are descriptive training-set effect sizes, not validated predictive signals. Their adjusted p-values indicate that they do not survive the multiple-testing correction.

## 5. Robustness and Sensitivity

The baseline configuration evaluated two event thresholds (0.02 and 0.05), three forward horizons (1, 3 and 5), and both directions.

These dimensions describe the tested configuration. They should not be interpreted as proof of robustness across market regimes, alternative universes, transaction-cost assumptions or independent datasets.

The statistical audit identified a limitation: ordinary one-sample t-tests on overlapping forward returns may violate the independence assumption. Follow-up work should use inference methods that account for serial dependence and overlap, and should examine effect-size stability across independent samples and market regimes.

## 6. Limitations

- No hypothesis survived the specified FDR threshold.
- No confirmatory out-of-sample validation was possible because no candidate passed training-set FDR.
- The tested universe is based on a current constituent snapshot and may introduce survivorship bias.
- Overlapping forward returns can violate independence assumptions in conventional t-tests.
- Statistical significance does not establish economic significance, causality or profitability.
- Transaction costs, spreads, slippage, market impact, turnover and execution constraints require separate evaluation.
- Results may depend on the chosen universe, sample period, thresholds and methodology.
- Relationships discovered in one sample may not generalise to other periods, instruments or frequencies.

See [limitations.md](limitations.md) for the project-level limitations register.

## 7. Null Result and Conclusion

The engine completed its training discovery scan, tested 1,923,594 hypotheses and identified zero FDR survivors at q < 0.05.

This is a valid negative baseline result for the tested configuration. It is not evidence of a profitable strategy, and no out-of-sample predictive performance is claimed. The lack of FDR survivors also means that no confirmatory candidate-level OOS result can be reported from this run.

Further research should investigate statistical power, effect-size stability, dependence-aware inference, point-in-time universe construction and robustness on independent samples before making predictive or economic claims.

## 8. Reproduction

From the repository root, create and activate a virtual environment, install the dependencies, run the test suite, and execute the baseline pipeline:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m pytest
python run_pipeline.py
```

The baseline test run recorded 8 passed and 0 failed. The pipeline downloads market data and therefore requires internet access. Yahoo Finance data and the current universe snapshot can change; exact counts may differ on a fresh run. The recorded baseline figures in this note refer to the documented audit, not a guarantee that a rerun will reproduce identical results.

## References

- Benjamini, Y. and Hochberg, Y. (1995). Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. *Journal of the Royal Statistical Society: Series B*, 57(1), 289–300.
- Yahoo Finance daily adjusted-price data accessed through the [yfinance](https://github.com/ranaroussi/yfinance) Python package.
- Current listed-security universe snapshot: [zyhe16/top-us-stock-tickers](https://github.com/zyhe16/top-us-stock-tickers).
