# Night Owl implementation plan

## Decision and evidence
Estimate eight-week operating contribution, then ask whether the fee waiver changes economics per assignment. Separate the decision to open stores from the decision to subsidize delivery. Use the supplied v1.1 README, questions, cost sheet and fee schedule. Keep the nine originals in Data unchanged and outside Git.

## Work sequence and review gates
1. Inventory the six CSVs and cost JSON. Profile every field and reconcile status exclusions once. Verify aliases, duplicate equivalence, refund pairing and source clock.
2. Build local DuckDB and Parquet facts. Enforce dimension keys and one-to-one refund attachment. Keep every assignment. Use fixed-point money.
3. Execute twelve SQL files and compare against an independent Python calculation. Q6 and Q7 require the cost ledger as a prerequisite.
4. Reconcile allocated costs with the complete enabled-store calendar. Show segment economics, operating thresholds and scenarios.
5. Check assignment integrity, pre-period balance and exposure. Compare users with zeros retained, quantify uncertainty, and check time variation.
6. Build five core Streamlit views from aggregate data. Prepare decision and AI evidence before adding customer, forecasting and restricted Q&A extensions.
7. Run regression tests, generate the report and one-page memo, inspect renders, finish AI record, deployment and interview notes. Rebuild from source and repeat checks. Only local commits are authorized.

## Decisions to verify
- Source and city differ across some repeated IDs. Collapse only after validating normalized business fields. Never identify a refund as a duplicate of its original.
- UTC has a Z suffix. Treat naive app times as IST given the documented two-clock system and exact source split. Attribute linked refunds by original order even if processed later.
- The cost sheet explicitly uses 22% of (GMV minus discount) plus fee. Use this literally for the headline. Separately show the sensitivity if returned GMV reverses goods margin. No promo funding split is provided. Confirm this convention with Finance before rollout.
- Charge all enabled nights through the end of week 16. Allocate active nights to orders. Keep idle nights explicit and choose an additive split for hour and arm views. Document any split as accounting convention.
- No randomized access to Night Owl itself. Check for evidence of daytime substitution, but limit experimental causal claims to the fee offer. Treat eight weeks as short follow-up.
- Windows treats the requested answer CSV names as identical. Keep one canonical lowercase path and support the capitalized alias on case-sensitive rebuilds.
- Distribution rights are unspecified. Exclude raw and customer-level outputs. Use aggregate dashboard extracts and document any limits on slicing.
