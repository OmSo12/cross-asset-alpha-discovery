# Research Figure Catalog — Alpha Discovery Engine

This catalog records which figures are available from the documented baseline and which requested comparisons cannot be reported from the current evidence.

## Generated baseline figures

The following PNGs were generated locally from the recorded Alpha Discovery baseline. They should be uploaded to this directory without changing their contents:

| File | Content |
|---|---|
| `01_pvalue_histogram.png` | Distribution of raw return p-values across 1,923,594 hypotheses. |
| `02_bh_adjusted_pvalues.png` | Distribution of Benjamini–Hochberg adjusted p-values; zero FDR survivors at q < 0.05. |
| `03_raw_vs_adjusted_pvalues.png` | Raw-versus-adjusted p-value comparison. |
| `04_significance_counts.png` | Raw-threshold counts compared with zero FDR survivors. |
| `05_return_edge_distribution.png` | Distribution of estimated training-set return edges. |

These are descriptive training-scan figures. They do not establish predictive performance, economic significance, or tradability.

## In-sample versus out-of-sample comparison

No candidate passed training-set FDR at q < 0.05. Therefore, zero candidates were eligible for confirmatory out-of-sample evaluation. A candidate-level in-sample/OOS edge plot would have no selected candidates to compare. The correct recorded result is **0 candidates advanced**, not an OOS edge of zero.

## Other requested figures

- **Equity curve with confidence band:** not available as a validated strategy equity curve because the baseline produced no selected candidate and no confirmatory OOS backtest.
- **Inventory distribution:** not applicable to this cross-asset signal-discovery project.
- **Markout curves:** not applicable to this daily-bar relationship-discovery baseline; it does not record quote-level or fill-level markouts.

Do not substitute synthetic or fabricated measurements for these unavailable figures.
