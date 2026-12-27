# Zippto Night Owl
### Late-Night Delivery Intelligence

AccioJob India AI Open · Round 2 · Data Analyst (Gen AI)

[Open the live dashboard](https://codingpatient-zippto-night-owl.static.hf.space/index.html) · No sign-in required. The first visit can take about a minute. The CFO memo and full report are available while the app loads.

**Freeze expansion and end the blanket fee waiver.** Retest paid delivery in Bengaluru. Pilot a smaller Mumbai footprint if operationally feasible. Review closure in Hyderabad and Gurugram only where nightly costs are avoidable.

[Decision benchmarks](BENCHMARKS.md) · [Analytical report](reports/Zippto_Night_Owl_Report.pdf) · [CFO memo](reports/CFO_Memo.pdf) · [12 SQL answers](reports/business_answers.md) · [Experiment](reports/experiment_analysis.md) · [Audit](reports/data_quality_report.md) · [Walkthrough](INTERVIEW_PREPARATION.md)

## What the data show

|Measure|Result|
|---|---|
|Orders after launch|173,726 deliveries, including 29,343 at night|
|Operating contribution|INR -21.52 per night order and +97.17 per day order|
|Night service|INR 631,513 loss across 896 enabled store-nights|
|Break-even at observed mix|47.22 orders per store-night versus 32.75 observed|
|Free delivery|14.85% more night orders per assignment, INR 12.48 less night contribution before store costs|
|Next four weeks at unchanged policy|14,152 projected night orders, based on a seasonal naive model|

The waiver increased frequency but showed no clear conversion improvement. The estimated change in all-hours variable contribution was INR -7.47 per assigned user (95% interval -13.77 to -1.16). Eight weeks cannot establish long-term retention or the causal effect of opening stores.

## How to review the decision

|Question|Evidence|What to check|
|---|---|---|
|Can stores cover the night shift?|[Break-even by city](reports/operating_benchmarks.csv)|Bengaluru covered 96.54% of the bill and broke even in three of eight weeks. Only SBEN01 covered its costs over the full period.|
|Did free delivery pay for itself?|[Fee benchmark](reports/waiver_benchmark.csv)|The offer needed 66.37% lift at the observed free-order margin to match control.|
|Where should paid delivery be tested?|[Pricing scenarios](reports/pricing_scenarios.csv)|Bengaluru's modeled eight-week contribution is +₹75,430. Mumbai's interval spans zero. These estimates assume stable capacity and behavior.|
|Did nights deliver faster?|[Service measures](reports/economics_bands.csv)|Q5 compares promises of different lengths. With a common ten-minute target, night reached 28.35% versus 66.58% by day.|

Start with the memo, then open the dashboard's Executive Overview. Choose a city to see store benchmarks. Experiment Analysis always keeps both arms. Data Quality & Answers contains the original wording, answers, SQL, independent checks and PDF downloads.

## Run locally on Windows

Use Python 3.12 from the repository root. These instructions clear inherited Python module paths for this PowerShell session to prevent unrelated packages from leaking into the environment.

```powershell
$env:PYTHONPATH = ""
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pip check
```

If script execution is restricted, replace the activation step with `$env:Path = "$PWD\.venv\Scripts;$env:Path"`. Alternatively call `.\.venv\Scripts\python.exe` directly, including `-m streamlit run app.py`.

### Dashboard only

The committed aggregate extracts and reports are sufficient. Run the following and open the printed local URL, normally [localhost:8501](http://localhost:8501).

```powershell
streamlit run app.py
```

No API key or database server is required. The local app uses the project environment's Plotly bundle. Standalone HTML chart exports under reports use the Plotly CDN and require connectivity. The PDFs work offline.

### Rebuild from raw data

Use the [official v1.1 ZIP](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) supplied with the brief. Extract its nine files directly into **Data/** with that capitalization. The existing assessment workspace already has them. Do not replace those originals. A fresh checkout needs the six CSVs named in the [dictionary](DATA_DICTIONARY.md), cost_sheet.json, questions.md and README.md. The included questions.md specifies all 12 questions. The pipeline checks all nine hashes against [the original manifest](reports/input_hashes.json) before rebuilding. A difference stops the run to protect this release's accounting assumptions. Restore the original files or explicitly revalidate a new data version.

```powershell
python run_pipeline.py
python -m pytest
```

The rebuild overwrites derived tables, aggregate files and generated reports. Run it with the dashboard stopped and no other writer holding processed/night.duckdb. It does not modify Data/. The assertion tests target v1.1 and its observed values. The decision narrative is also specific to this release. Re-review all interpretation if the input or cost assumptions change. Open notebooks/01_data_profiling.ipynb with the same virtual environment in a Jupyter-compatible editor to rerun the audit separately.

## Architecture

```mermaid
flowchart LR
    A[Local v1.1 files] --> B[Pandas profiling and validated event selection]
    B --> C[DuckDB model and private Parquet]
    C --> D[12 SQL queries]
    A --> E[Independent Pandas replication]
    D --> F[Validated answers]
    E --> F
    C --> G[Economics and user-level statistics]
    C --> H[Grouped PyArrow extracts]
    G --> I[ReportLab PDFs and reports]
    F --> I
    G --> J[Streamlit and Plotly]
    H --> J
    F --> J
```

|Path|Responsibility|
|---|---|
|src/profiling.py, notebooks/|Source profiles, checks and exclusion bridge|
|sql/model.sql, src/database.py|Validated dimension joins, exact amounts, cost allocation, assignment mart|
|sql/business_questions/, src/answers.py|Twelve standalone DuckDB queries and independent Python validation|
|src/benchmarks.py, src/dashboard.py|Observed cost coverage, pricing alternatives, confidence intervals and executive charts|
|src/economics.py, src/charts.py|Reusable summaries, sensitivity grid and interactive financial figures|
|src/experiment.py|NumPy, SciPy and Statsmodels inference at user level|
|src/audience.py, aggregates/|Grouped ledger, exact filtered counts and suppressed hourly chart values|
|src/forecasting.py, src/questions.py|Daytime comparison, rolling validation and local approved questions|
|app.py, .streamlit/|Six dashboard views, navigation, filters, CSV export and styling|
|src/reporting.py, reports/|PDF generation, evidence tables and decision record|
|tests/|Boundary fixtures, integration checks, Streamlit AppTest and PDF validation|

To execute a single query after rebuilding, use this example from PowerShell.

```powershell
python -c "import duckdb,pathlib; db=duckdb.connect('processed/night.duckdb', read_only=True); db.sql(pathlib.Path('sql/business_questions/q06.sql').read_text()).show()"
```

## Definitions and caveats

- Use the original purchase time in IST. Night runs from midnight inclusive to 04:00 exclusive. Launch was 28 September 2026. The sample ends 22 November. Week 1 in the dashboard is the first post-launch week.
- Keep one normalized event per complete ID, remove QA and cancellations, and pair each negative -R event with its original delivery. Gross GMV is the original basket. Net GMV subtracts refunds. On time means elapsed minutes at or below the promise. Night promises were 15 minutes and day promises 10, so on-time rates alone do not establish speed.
- Revenue follows the supplied 22% of discounted GMV plus collected delivery fees. Subtract the local rider tariff, INR 7 packaging and INR 2,300 per enabled store-date. The sheet does not define return recovery. [Sensitivity](reports/unit_economics.md) shows the impact of reversing 22% of refunded GMV.
- Active store-date costs follow orders. An idle night stays in its city, store and week and splits equally over four hours and two arms. Recompute ratios after summing. Hours and arms describe allocations. Only genuinely removable costs are savings.
- Group filters describe operational slices. Inference deliberately uses both full assignment arms. Unconditional repeat means at least two night orders among all assignments. Q8 measures repeat among active night buyers. Dashboard repeat applies to the selected band.
- Assignment balance, per-user Welch tests, proportion tests, 2,500 whole-user bootstrap draws for AOV and paired changes over time are documented in the experiment report. Shared store costs do not change with the fee offer at constant capacity.
- [Daytime comparisons](reports/daytime.md) are observational. [Forecast ranges](reports/forecast.md) use overlapping backtest errors. The local matcher supports four example topics, all twelve official questions and their IDs and sends no data externally.

## Verification and packaging

```powershell
ruff check src tests app.py run_pipeline.py package_dashboard.py package_space.py
ruff format --check src tests app.py run_pipeline.py package_dashboard.py package_space.py
python package_space.py
git archive --format=zip --output=Zippto_Night_Owl_Release.zip HEAD
```

The packaging script builds `Night_Owl_Dashboard.zip` from an explicit list of runtime assets and embeds those files in `tmp/Night-Owl-Static/index.html`. Run the final command after committing the reviewed version. It bundles the tracked files at HEAD, including SQL, tests, analysis code and documentation. The snapshot omits history. These commands only build local files.

See [deployment](DEPLOYMENT.md), [AI judgment](AI_USAGE.md), [rubric checklist](CHECKLIST.md) and [final audit](FINAL_AUDIT.md).
