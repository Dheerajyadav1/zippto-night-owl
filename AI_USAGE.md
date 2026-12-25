# AI judgment log

Codex inspected the supplied files, drafted the engineering plan and proposed using the cost sheet literally. The candidate must evaluate the refund convention and decision thresholds before defending them. The brief supplies the launch date and target audience.

Inspection found 1,133 exact row repeats but 3,702 repeated event IDs. Profiling only exact copies would miss mixed source and spelling variants. This is a data finding, not an invented AI correction. Subsequent checks and actual implementation mistakes are recorded below.

## Audit correction
My initial AI-generated guard rejected any row where discount exceeded positive GMV. It stopped the audit. Grouping the offending rows by is_test and status revealed 163 delivered and 8 cancelled QA events and zero real exceptions. A preliminary lookup also failed on the QA customer absent from the master. The corrected pipeline reports these rows, permits them only when explicitly flagged as tests, and excludes each test event once after deduplication. Verification left 316,981 real deliveries and no unexplained unmatched customer keys.

## What the assistant contributed and how to reproduce the checks

|Work|AI contribution|Evidence and review|
|---|---|---|
|Definitions|Read local README, questions and cost schedule. Proposed treating unmarked app clocks as IST.|All 102,224 Z rows match legacy records. Equivalent duplicate clocks agree after conversion. Boundary tests exercise midnight and 04:00.|
|SQL and finance|Built the full calendar and integer remainder allocation.|A separate Pandas calculation keeps the last event copy, adds explicit offsets and prices the calendar by multiplication. All 12 outputs agree. Tests check empty nights separately.|
|Experiment|Proposed user-level Welch, proportion and AOV resampling methods.|Reconcile to 42,000 assignments, check measured balance and fee compliance, report the full per-user interval. Repeated orders stay together.|
|Dashboard and forecast|Generated Streamlit views, forecast comparisons and a local question matcher.|AppTest drove six pages, a filtered store and an empty slice. Rolling folds reproduce predictions from training prefixes. No external model receives orders.|
|Communication|Drafted the memo, report and walkthrough.|Compare decision evidence with the linked outputs. Visually inspect PDF renders. The candidate should describe AI assistance openly.|

## Additional review
The initial export removed identifiers but still contained sparse hourly totals. Reviewing cell sizes found single-order groups. The current deployment ledger groups by band and its smallest cell has 55 orders. Hourly charts expose only rounded contribution per order for groups of five or more. This is a disclosure precaution, not a formal privacy guarantee. Publish a clean snapshot only after confirming permissions.

## Human decisions still needed
The cost notes do not specify recovery on refunds. The headline applies the stated formula literally and a sensitivity reverses goods margin on returns. Confirm with Finance. Assess which operating expenses can be saved, whether the suggested four-week pilot is long enough, and which service constraints matter. The fee experiment cannot answer the effect of providing night access. No claim is made that a candidate or a finance reviewer has independently signed off.
