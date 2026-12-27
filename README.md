# Zippto Night Owl

**Should Zippto keep delivering groceries between midnight and 4 am?**

An eight-week pilot across Bengaluru, Mumbai, Hyderabad and Gurugram tested whether overnight demand could cover store costs and whether free delivery was worth offering.

[Live dashboard](https://codingpatient-zippto-night-owl.static.hf.space/index.html) · [Analytical report](reports/Zippto_Night_Owl_Report.pdf) · [One-page CFO memo](reports/CFO_Memo.pdf) · [12 business answers with SQL](reports/business_answers.md)

## Recommendation

Pause expansion and test paid night delivery in Bengaluru. The pilot lost **₹6,31,513** after store costs. Bengaluru came closest to covering its store bill at **96.54%**. A paid-only scenario there suggests a possible surplus of ₹75,430 over eight weeks, assuming customer behaviour and capacity hold steady. A pilot would test that assumption.

| Decision | Evidence | Implication |
|---|---|---|
| Can night orders cover the shift? | Each delivery contributed ₹48.71 before store costs. The store bill averaged ₹70.23 per delivery. | Night contribution was **−₹21.52 per order** versus +₹97.17 by day. |
| How much demand would break even? | Stores averaged 32.75 orders per night. The current mix requires 47.22. | Check which expenses would actually disappear before reducing hours. |
| Did free delivery pay for itself? | Orders per assigned customer rose 14.85%. Matching paid delivery would require 66.37% at the observed margin. | The waiver reduced night contribution before store costs by **₹12.48 per assigned customer**. |
| Were deliveries faster at night? | 80.31% met the 15-minute night promise. With the same 10-minute target, 28.35% qualified at night versus 66.58% by day. | Compare service using the same time limit. |

[Decision benchmarks](reports/benchmarks.md) · [City-level pricing scenarios](reports/pricing_scenarios.csv) · [Store results](reports/economics_stores.csv)

## Explore the dashboard

Open the [interactive dashboard](https://codingpatient-zippto-night-owl.static.hf.space/index.html) without signing in. The first load can take about a minute. The report and memo are available during startup.

1. In **Executive Overview**, select **Night only**. The view changes from 173,726 deliveries to 29,343.
2. In **Unit Economics**, choose **Bengaluru** to compare stores and test demand or cost changes. Only SBEN01 covered the full night charge over the pilot.
3. In **Experiment Analysis**, compare paid and free delivery. This page retains all 42,000 assigned customers, including nonbuyers.
4. In **Data Quality & Answers**, open **Q6** to inspect how store costs enter contribution per order.

## Evidence and methods

| Area | What to review |
|---|---|
| Data quality | [Audit](reports/data_quality_report.md) and [profiling notebook](notebooks/01_data_profiling.ipynb) reconcile 340,249 raw events to 316,981 deliveries across all 16 weeks. |
| Unit economics | [Cost model](sql/model.sql) and [financial reconciliation](reports/unit_economics.md) include all 896 scheduled store-nights, even those with zero orders. |
| Business questions | [12 SQL queries](sql/business_questions/) and [independent Python calculations](src/answers.py) check each [reported answer](reports/business_answers.md). |
| Fee experiment | [Experiment analysis](reports/experiment_analysis.md) covers assignment balance, repeat behaviour, uncertainty and the fading order lift. |
| Customer behaviour and demand | [Daytime comparison](reports/daytime.md) and [forecast validation](reports/forecast.md) examine displacement and forecast 14,152 night orders over four weeks at unchanged policy. |
| Decision and review | [CFO memo](reports/CFO_Memo.pdf), [decision rationale](reports/decision.md), [AI use and corrections](AI_USAGE.md) and [data dictionary](DATA_DICTIONARY.md). |

The pilot ran from **28 September to 22 November 2026**. Night includes orders placed from midnight up to, but excluding, 04:00 Indian Standard Time. The analysis links refunds to their original purchases. Net merchandise value subtracts refunds. For contribution, the supplied formula uses 22% of the discounted basket plus delivery fees, less rider, packaging and store costs. Reversing the goods margin on refunds would bring the night result to −₹24.36 per order.

The randomized experiment tested the delivery fee. Both groups could order at night, so the test cannot establish the effect of opening stores overnight. The daytime comparison is observational.

## Run locally

Use Python 3.12 in a virtual environment at the repository root. The dashboard runs on the included aggregate data and reports. No account, API key or raw customer records are needed.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

To check the dashboard and report layouts from a fresh checkout, install the development dependencies.

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q tests/test_app.py tests/test_artifacts.py::test_report_layout
```

### Rebuild the analysis

Download the [official assignment dataset, version 1.1](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) and extract its nine files directly into `Data/`. The [input manifest](reports/input_hashes.json) lists the expected names and checksums. The original data and local DuckDB database stay outside Git.

With the development dependencies installed and the dashboard stopped, run the following from the repository root. The pipeline regenerates the database, aggregate tables and reports. The full test suite uses these local inputs and outputs.

```sh
python run_pipeline.py
python -m pytest -q
```

See the [hosting guide](hosting/README.md) to reproduce the browser version of the Streamlit app.

---

AccioJob India AI Open · Round 2 · Data Analyst (Gen AI)
