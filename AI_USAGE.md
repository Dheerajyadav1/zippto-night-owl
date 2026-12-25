# AI judgment log

Codex inspected the supplied files, drafted the engineering plan and proposed using the cost sheet literally. The candidate must evaluate the refund convention and decision thresholds before defending them. The brief supplies the launch date and target audience.

Inspection found 1,133 exact row repeats but 3,702 repeated event IDs. Profiling only exact copies would miss mixed source and spelling variants. This is a data finding, not an invented AI correction. Subsequent checks and actual implementation mistakes are recorded below.

## Audit correction
My initial AI-generated guard rejected any row where discount exceeded positive GMV. It stopped the audit. Grouping the offending rows by is_test and status revealed 163 delivered and 8 cancelled QA events and zero real exceptions. A preliminary lookup also failed on the QA customer absent from the master. The corrected pipeline reports these rows, permits them only when explicitly flagged as tests, and excludes each test event once after deduplication. Verification left 316,981 real deliveries and no unexplained unmatched customer keys.
