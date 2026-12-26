# Release verification

**27 December 2026 · Local review of v1.1**

All seven mandatory areas have local evidence in the [assessment checklist](CHECKLIST.md). The project remains on this computer. No deployment, repository publication or submission took place.

## Reproduction

|Check|Result|
|---|---|
|Source integrity|All nine SHA-256 digests match the [original manifest](reports/input_hashes.json). Local rebuilds use the original files and stop on changed input.|
|Runtime|Python 3.12.10 on Windows, virtual environment, inherited PYTHONPATH cleared. `python -m pip check` found no broken requirements.|
|Rebuild|Ran `python run_pipeline.py` from the nine supplied files. The build produced the DuckDB model, Parquet extracts, SQL results, charts, experiment and forecast tables, analytical PDF and CFO memo.|
|Test suite|**34 passed in 21.92 seconds** with `python -m pytest -q`. Includes 12 separately parameterized SQL checks, a synthetic idle shift and checks for misleading partial thresholds.|
|Code checks|Ruff lint and formatting checks passed across all 22 Python files.|
|PDF review|14 report pages and one standalone memo page. Text extraction and page counts passed. Rendered and inspected the pages, including revised business and experiment tables. No clipping or missing glyphs were visible. Poppler warned about system mappings for Symbol and ArialUnicode. The files use Helvetica and Courier with INR labels.|
|Earlier clean install|During the 25 December review, a separate Python 3.12 environment installed the pinned packages with pip, rebuilt the project and executed all four notebook code cells in a local kernel. This revision used the project environment with Ruff added for development.|
|Candidate materials|60 numbered questions, timed script and three submission lines totaling 454 characters including the final newline.|

## Numerical evidence

- **Delivered population.** From 340,249 raw events, remove 3,702 duplicate rows, 900 test events, 10,005 linked returns and 8,661 cancellations, in that order. This leaves 316,981 deliveries. The 102,224 UTC flags are counted before exclusions.
- **Twelve answers.** All DuckDB queries matched the stored results and a separate Pandas calculation. The replication keeps the last equivalent event, uses explicit time offsets, joins store cities and calculates the calendar by multiplication. The CSV, guided answers and SQL references agree.
- **Financial bridge.** After launch, INR 97,003,805.44 gross less INR 1,882,781.03 in returns gives INR 95,121,024.41 net GMV. Day and night contribution sum to INR 13,398,800.3296. Night contribution before stores was INR 1,429,286.5704. Deducting INR 2,060,800 across 16 stores and 56 nights yields INR −631,513.4296. There were zero idle nights in the pilot. The synthetic test verifies charges on an empty date.
- **Operating threshold.** The observed 29,343 night deliveries cover 69.36% of store charges. At unchanged unit economics, 42,308 deliveries are needed. Outputs omit night operating thresholds on all-hours, day-only, hourly and individual-arm summaries. For each city, the tests check the first whole order count that covers cost.
- **Experiment.** 20,902 control and 21,098 free assignments, including 4,420 people with no deliveries and 33,032 with no night delivery. No observed night fee exceptions. Frequency rose 14.85% and night contribution before stores fell INR 12.48 per assignment, with a 95% interval from −14.16 to −10.80. Check the [test design and weekly results](reports/experiment_analysis.md) before interpreting secondary outcomes.
- **Pricing and service.** Weighting paid and waiver scenarios by actual assignments recovers each city's observed contribution. Only Bengaluru's paid estimate has a positive lower endpoint. The night on-time numerator is 23,566 under the official 15-minute promise and 8,319 under a common ten-minute cutoff. Both use 29,343 deliveries.
- **Forecast and cohort checks.** The day comparison retains nonbuyers. Forecast tests reconstruct each prediction using the training prefix. Seasonal naive achieved 5.39% WAPE over the 28-day horizon and projects 14,152 night orders at unchanged policy. Smoothing leads at seven days. The three long validation windows overlap.

## Dashboard and packaging

- The loopback health endpoint returned `ok`. The six pages passed Streamlit AppTest. Filters exercised city, store, week, band, arm, scenario controls and reset. Bengaluru / SBEN01 / week 1 / Night / control returned 162 deliveries. SBEN06 returned an empty view. Reset restored 173,726 deliveries.
- All 704 store-week-band-arm cells reconciled to DuckDB for counts, GMV, refunds, contribution and on-time deliveries. The experiment page preserves both full assignment groups. Guided Q&A handled four example topics, all 12 original questions and IDs, and rejected unsupported input.
- Extracted the 32-file dashboard ZIP into a separate folder. Verified the imported app module came from that folder. All six pages ran without access to a local project database or raw files in the extraction. Initial AppTest execution including imports took 4.990 seconds. Switching to Night took 0.313 seconds and showed 29,343 orders and INR −21.52 per order. These are single local measurements, excluding browser rendering and network latency.
- The previous version's overview and economics pages were inspected in Chrome on 25 December. The current Windows session did not yield a usable Chrome screenshot. The latest visual layout, mobile behavior and cloud response times still need a browser review.
- Three aggregate Parquets total 150,133 bytes. The smallest financial cell contains 55 orders. Hourly values suppress groups smaller than five and present only rounded contribution per order. No customer, order or rider IDs appear in the extracts. Tracked files exclude raw inputs, private processing outputs, virtual environments and secrets files. A limited text scan found no obvious access keys, private key headers or workstation paths. These checks do not guarantee anonymity.

## Remaining decisions

1. Confirm refund recovery and which operating costs would disappear on closure. Reversing 22% of refunded GMV would increase the night loss to INR 24.36 per order.
2. Only fee policy was randomized. City estimates assume unchanged user response and capacity. Their nominal intervals omit structural change and multiple comparisons. Validate the proposed Bengaluru pilot and measure retention over a longer period.
3. Confirm permission to redistribute derived content. Earlier private commits contain finer hourly aggregates. Keep the genuine development history and review sharing separately from the hosting snapshot. Follow [deployment instructions](DEPLOYMENT.md) only after authorization.
4. Verify the candidate portal's actual deadline. The [event page](https://acciojob.com/aiopen) shows Round 2 through 27 December. The [rules](https://acciojob.com/aiopen/rules) list submission at 11:59 PM on 26 December. The portal and external live link have not been verified. The candidate still needs to rehearse and complete the walkthrough.
