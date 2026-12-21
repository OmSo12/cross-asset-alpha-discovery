# Research Limitations — Alpha Discovery Engine

## 1. Historical Data Coverage

- The baseline universe contains 500 assets and evaluates 1,923,594 generated hypotheses.
- The exact historical start and end dates, data-source coverage, and any survivorship or missing-history effects must be reported alongside future results.
- Results are limited to the historical sample used in the current run; broader temporal coverage has not been established.

## 2. Market-Regime Dependence

- Relationships between assets may change across volatility, liquidity, trending, and crisis regimes.
- The current baseline does not establish that discovered relationships remain stable across distinct market regimes.
- Regime-specific performance and stability analysis remain necessary.

## 3. Transaction Costs

- The baseline discovery results do not establish net returns after transaction costs.
- Commissions, bid-ask spreads, slippage, market impact, and turnover-related costs must be incorporated before interpreting an observed return edge as tradable.
- No profitability claim should be made without a documented cost model.

## 4. Multiple Hypothesis Testing

- The baseline generated 1,923,594 hypotheses.
- Benjamini–Hochberg correction is applied across the generated discovery rows at a 5% FDR threshold.
- Zero hypotheses survived this correction.
- Forward-return windows can overlap, which may violate the independence assumptions of the ordinary one-sample t-test and affect the reliability of raw p-values.

## 5. Out-of-Sample Validation

- The pipeline uses a chronological 80/20 training/held-out split.
- Discovery is performed on training data.
- The dashboard contains a held-out evaluation path, but its end-to-end implementation and results have not yet been independently verified.
- Predictive performance out of sample is therefore not established.

## 6. Generalisability

- Findings are limited to the assets, historical period, event thresholds, and return horizons included in the experiment.
- Results cannot automatically be generalised to other instruments, markets, frequencies, or future periods.
- Broader claims require independent testing on additional periods and instruments.

## Conclusion

The current baseline is a research and discovery exercise. It has not established FDR-significant relationships, net-of-cost profitability, or robust out-of-sample predictive performance. These limitations should accompany any presentation of its results.
