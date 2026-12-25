# Unchanged-policy demand scenario

Model selected by smallest pooled 28-day WAPE on three expanding Monday-start holdouts, using daily deliveries. A 7-day check uses six origins. Seasonal naive repeats the last seven days. Estimated additive seasonal smoothing uses a seven-day cycle without trend. Every fit sees only prior dates. MAE measures orders per day. WAPE divides absolute misses by actual volume.

| model              |   horizon |   origins |    mae |   wape_pct |
|:-------------------|----------:|----------:|-------:|-----------:|
| Seasonal naive     |        28 |         3 | 27.667 |      5.391 |
| Additive smoothing |        28 |         3 | 29.869 |      5.820 |
| Additive smoothing |         7 |         6 | 21.904 |      4.253 |
| Seasonal naive     |         7 |         6 | 22.238 |      4.318 |

**Seasonal naive** refitted on all 56 days yields 14,152 orders over the next four weeks. Monday labels mark week starts.

| date                |   orders |    low |   high |
|:--------------------|---------:|-------:|-------:|
| 2026-11-23 00:00:00 |   3538.0 | 3307.0 | 3769.0 |
| 2026-11-30 00:00:00 |   3538.0 | 3307.0 | 3769.0 |
| 2026-12-07 00:00:00 |   3538.0 | 3307.0 | 3769.0 |
| 2026-12-14 00:00:00 |   3538.0 | 3307.0 | 3769.0 |

Low and high are a planning range using the empirical 90th percentile of absolute weekly errors within complete folds (+/- 231). Folds overlap and the same folds inform model selection. This range has no guaranteed coverage. Eight weeks cannot measure holiday effects, pricing changes, closures or durable growth. Reforecast after any operational change. See backtest.csv for every origin and the dashboard for the actual vs one-week-ahead trace.
