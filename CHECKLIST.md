# Assessment review

The weights below come from the assignment. They describe the evaluation rubric. The evaluator awards marks.

## Mandatory work

|Area|Marks|Where to look|What to verify|
|---|---:|---|---|
|M1 · Data quality|12|[Audit](reports/data_quality_report.md) · [Issue ledger](reports/data_quality_audit.csv) · [Notebook](notebooks/01_data_profiling.ipynb)|Page 2. Reconcile 340,249 raw rows with 316,981 deliveries. Count UTC flags before exclusions.|
|M2 · Unit economics|18|[Cost model](sql/model.sql) · [Unit economics](reports/unit_economics.md) · [Benchmarks](BENCHMARKS.md)|Pages 4–5 and 9. Reconcile 896 store-nights and ₹20,60,800 in charges. Distinguish allocated cost from savings.|
|M3 · Business questions|20|[Twelve answers with SQL](reports/business_answers.md) · [Queries](sql/business_questions/) · [Independent replication](src/answers.py)|Page 3 and pages 12–14. Execute each query and match every answer row to the independent calculation.|
|M4 · Experiment|20|[Experiment analysis](reports/experiment_analysis.md) · [Effects](reports/experiment_effects.csv) · [Weekly results](reports/experiment_weekly.csv)|Pages 6–7. Retain all 42,000 assignments. Explain 14.85% lift, uncertainty, novelty and the ₹12.48 contribution loss per assignment.|
|M5 · Dashboard|12|[Streamlit app](app.py) · [Interaction tests](tests/test_app.py)|Use city, store, week, band and group. Verify 162 deliveries in the SBEN01 example, empty state at SBEN06, then reset. Check both arms remain visible in the experiment.|
|M6 · CFO memo|10|[One-page memo](reports/CFO_Memo.pdf) · [Decision](reports/decision.md)|Page 11. State the decision, quantify the exposure and define the pilot review point.|
|M7 · AI judgment|8|[AI record](AI_USAGE.md) · [Benchmark tests](tests/test_benchmarks.py)|Page 10. Explain how the QA check failed, how the denominator was corrected and what still requires judgment.|

Page references refer to the [14-page analytical report](reports/Zippto_Night_Owl_Report.pdf).

## Bonus work and walkthrough

The brief allows up to 30 bonus marks. [Daytime behavior](reports/daytime.md) addresses baseline selection. [Forecast validation](reports/forecast.md) compares both models at seven and 28 days. [Guided Q&A](src/questions.py) returns only approved results with a query or metric.

The project and walkthrough each account for half of the final evaluation. The [walkthrough guide](INTERVIEW_PREPARATION.md) includes a 60-second opening, a three-minute explanation, a timed route, 60 questions and follow-ups.

## Implementation milestones

- [x] 00–02 · Source inventory, definitions, profiling, cleaning, refund links and assignment model.
- [x] 03–05 · Twelve SQL queries, financial reconciliation, experiment and uncertainty estimates.
- [x] 06–08 · Six dashboard pages, optional analyses, automated and independent checks.
- [x] 09–11 · Analytical report, CFO memo, AI judgment and visual PDF inspection.
- [x] 12–14 · [Local setup](README.md), [model dictionary](DATA_DICTIONARY.md), version history and [deployment instructions](DEPLOYMENT.md).
- [x] 15–16 · Walkthrough, [three-line description](SUBMISSION.txt), local rebuild and [verification record](FINAL_AUDIT.md).
- [ ] External release · Confirm permission, live access and portal requirements before publication or submission.
