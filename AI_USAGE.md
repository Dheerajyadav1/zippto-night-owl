# AI judgment log

Codex inspected the supplied files, drafted the engineering plan and proposed using the cost sheet literally. The candidate must evaluate the refund convention and decision thresholds before defending them. The brief supplies the launch date and target audience.

Inspection found 1,133 exact row repeats but 3,702 repeated event IDs. Profiling only exact copies would miss mixed source and spelling variants. The event key and equivalent normalized timestamps support the larger count.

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
The initial export removed identifiers but still contained sparse hourly totals. Reviewing cell sizes found single-order groups. The current deployment ledger groups by band and its smallest cell has 55 orders. Hourly charts expose only rounded contribution per order for groups of five or more. Small-cell suppression reduces disclosure risk. It cannot guarantee anonymity. Publish a clean snapshot only after confirming permissions.

## Corrections from the benchmark review

The original summary helper returned 193.89 orders per store-night in the combined export. That figure divided all 173,726 day and night deliveries by 896 night shifts. I caught the denominator mismatch while reviewing the exported rows against the charge calendar. The corrected calculation uses 29,343 night orders, or 32.75 per shift. Mixed, day-only, hourly and single-arm rows leave operating targets blank. The regression test is [test_no_operating_threshold_from_partial_allocations](tests/test_benchmarks.py).

The comparison of delivery promises also needed context. Q5 correctly used the promise on each row, but a reader could interpret 80.31% on time at night as evidence of faster delivery. Night orders had five additional minutes. The common ten-minute comparison uses the original delivery times and a separate numerator. The SQL check counts 8,319 night deliveries within ten minutes, compared with 23,566 within the actual promise.

For the price scenarios, Codex estimated each policy using all assignments in the relevant arm. The tests weight the alternatives by the observed assignment shares and recover each city's actual result. That identity checks the arithmetic. Whether behavior and capacity would stay stable under a citywide change remains a business judgment.

## Human decisions still needed
The cost notes do not specify recovery on refunds. The headline applies the stated formula literally and a sensitivity reverses goods margin on returns. Confirm with Finance. Assess which operating expenses can be saved, whether the suggested four-week pilot is long enough, and which service constraints matter. The fee experiment cannot answer the effect of providing night access. No claim is made that a candidate or a finance reviewer has independently signed off.
