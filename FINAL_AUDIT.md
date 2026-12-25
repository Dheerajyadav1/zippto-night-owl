# Final assessment audit

**Local verification, 25 December 2026.** The v1.1 build is ready for review. No GitHub publication, hosted deployment or assessment submission was performed.

## Acceptance evidence

|Area|Observed check|
|---|---|
|M1 · Data quality|Nine input SHA-256 values matched the original workspace inventory. All four notebook code cells executed in a local Jupyter kernel. Profile, issue ledger and count bridge generated.|
|M2 · Unit economics|16 enabled stores times 56 dates equals 896 nights. All had orders. The full cost of INR 2,060,800 reconciled by store-date. Synthetic two-night fixture includes one idle date.|
|M3 · Business answers|All 12 DuckDB queries executed. Python independently reproduced all numerical rows using the last equivalent copy, explicit offsets, store cities and direct calendar multiplication.|
|M4 · Experiment|42,000 distinct assignments. Control 20,902 and waiver 21,098. All 4,420 zero-delivery users retained. No unmatched real assignments or observed fee exceptions. The randomization unit stays the user.|
|M5 · Dashboard|Local loopback health endpoint returned ok. Inspected Executive Overview and Unit Economics in Chrome. Corrected a partly covered date line and verified the corrected overview. AppTest navigated all six pages and exercised city, store, week, band, group, reset and empty state.|
|M6 · Decision memo|ReportLab generated exactly one memo page. It contains the decision, three numerical arguments, uncertainty, risks and a proposed four-week gate.|
|M7 · AI judgment|AI_USAGE.md identifies the QA guard error, independent checks, privacy refinement and outstanding human judgments. The report includes an AI review section.|
|Bonuses|Daytime comparison includes nonbuyers. Rolling-origin forecast uses historical prefixes. The restricted matcher answered all four approved examples and declined unsupported input.|
|Documentation|README, model dictionary, local Git history, deployment instructions, 55 interview questions, timed walkthrough and three-line submission description prepared.|

## Reproduction and tests

- Created a separate Python 3.12.10 virtual environment via the Windows launcher and installed requirements-dev.txt with pip. Cleared inherited PYTHONPATH. pip check reported no broken requirements.
- Ran python run_pipeline.py from the nine existing raw files using that clean environment. The two rebuilt PDFs were unchanged from the inspected versions. PDF pages were rendered with Poppler and inspected visually. Poppler reported missing system mappings for Symbol and ArialUnicode. The report uses Helvetica and Courier with INR labels. No missing glyphs or overflow were visible.
- Ran python -m pytest -q in the clean environment. **25 passed in 15.53 seconds.** Tests cover UTC and launch edges, exact time bands, duplicate and refund integrity, source keys, charges, experiment denominators, all 12 answers, release privacy, forecast training prefixes, dashboard navigation and PDF structure. Fixtures never enter source data.
- First Streamlit AppTest run including imports took 4.239 seconds and the cached Night filter rerun took 0.210 seconds in one local measurement. These are local application timings. Browser/network and hosted performance can differ.
- Compared every one of 704 store-week-band-arm totals with DuckDB. The filtered SBEN01 / Bengaluru / week 1 / Night / control selection returned 162 orders. Switching to SBEN06 produced an empty state. Reset restored 173,726 deliveries.
- The three published Parquets total 145,961 bytes. Financial cells have at least 55 orders. Hourly chart values suppress fewer than five orders. No customer, order or rider keys appear in these extracts. Git tracking checks found no Data/, processed/, virtual environment, secrets file or private database. Pattern checks found no obvious API keys, private key headers, customer/order ID values or workstation paths in tracked text. These are scope-limited checks.

## Financial and statistical cross-checks

- 340,249 events minus 3,702 repeats, 900 tests, 10,005 refund events and 8,661 cancellations leave 316,981 delivered orders across both periods. The 102,224 UTC count precedes all exclusions.
- Post-launch GMV INR 97,003,805.44 less INR 1,882,781.03 in returns gives INR 95,121,024.41 net GMV. Day and night contribution sum to INR 13,398,800.3296.
- Night contribution before stores INR 1,429,286.5704 less INR 2,060,800 gives INR -631,513.4296. Night CM per order -21.52 and day +97.17. These are contribution figures before unprovided overhead.
- Night orders per assigned user 0.746706 free versus 0.650129 control. Relative lift 14.85%. Night contribution before stores changed by INR -12.48 per assignment, 95% interval -14.16 to -10.80. Allocated group comparisons also reconcile to the network loss but are descriptive.
- Seasonal naive won the 28-day backtest at 5.39% WAPE and projects 14,152 under unchanged policy. Smoothing leads at seven days. Time ordering is tested. The three overlapping long folds provide limited uncertainty evidence.

## Limitations and outstanding actions

1. Confirm how Finance treats refunded merchandise and which store costs actually disappear on closure. The cost-sheet headline and alternative refund sensitivity are shown separately.
2. Only the fee offer was randomized. Eight weeks cannot prove long-term retention or the causal effect of opening stores. Multiple secondary tests are exploratory. Operational slices are descriptive.
3. Published data are grouped, with small-hour suppression. Review the current snapshot and redistribution permissions before public sharing. Use the release snapshot instead of pushing earlier development history, which contains finer hourly aggregates. The app requires no keys. GitHub, Streamlit Cloud, mobile browsers and submission-portal behavior have not been tested externally.
4. Review the AI record, rehearse the walkthrough and decide on publication and submission. These actions remain with the candidate. No external release has been authorized.
