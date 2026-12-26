# Zippto v1.1 data dictionary

All currency is INR. IDs are text. See reports/profile.csv for field types, cardinalities, missingness and ranges.

|Source|Grain and keys|Other fields|
|---|---|---|
|orders.csv|340,249 source events including copies. order_id identifies the event after deduplication. A suffix -R denotes a refund.|customer_id, store_id, rider_id point to dimensions. city is a raw alias. created_at is text, source_system is app or legacy_pos. status is DELIVERED, CANCELLED or REFUNDED. is_test is Boolean.|
|orders.csv amounts|One set of values per event|gmv is gross basket or negative refund. discount is the recorded reduction, promo_code optional. delivery_fee is fee collected. promised_minutes is the SLA, delivered_minutes is elapsed time for delivered orders.|
|customers.csv|42,000 customer_id keys|city and signup_date (calendar date)|
|experiment_assignment.csv|42,000 customer_id keys|experiment_group (control or free_delivery) and assigned_at date|
|stores.csv|28 store_id keys|city and night_enabled Boolean|
|riders.csv|240 rider_id keys|city|
|cost_rider_by_hour.csv|24 IST hour keys, 0 through 23|rider_cost_per_order|
|cost_sheet.json|One policy|gross_margin_on_goods (fraction), packaging_cost_per_order, night_store_cost_per_store_per_night_inr and notes|

City mapping uses the store associated with every event. Bengaluru includes Bangalore, BLR and trailing-space bengaluru. Mumbai includes Bombay and mumbai. Gurugram includes Gurgaon and gurugram. Hyderabad includes Hyd and trailing-space hyderabad. Unknown pairs fail validation.

## Local model

- raw_orders has one row per CSV line with its UTC flag. dim_customers, dim_stores, dim_riders, dim_experiment and rider_rates retain their input grains.
- fact_refunds contains one deduplicated refund per original order with a positive refund amount. fact_orders has one real delivery per order_id, the local time, original GMV, attached refund, band, week and arm. `elapsed_minutes` and `promise` store the original whole minutes. `on_time` includes deliveries exactly on the promise.
- fact_store_nights has one enabled store and date per night including idle nights. fact_order_economics extends each delivery with revenue, variable costs, contribution before fixed costs and its active store allocation.
- mart_experiment_users has one row per assigned customer, including those with no purchases. The deployment directory contains only grouped outputs. Week numbers 1 to 8 in post-launch views begin Monday 28 September. Day means [04:00,24:00) IST and Night means [00:00,04:00).

## Deployment aggregates and units

|File|Grain|Units and fields|
|---|---|---|
|aggregates/ledger.parquet|city, store_id, wk, band, arm|`orders` and `on_time_orders` count deliveries and those meeting the recorded promise. `within_ten` counts arrivals within ten minutes. `minutes_sum` sums elapsed minutes. `nights` is the fixed charge divided by INR 2,300 and can be fractional for a single arm. Monetary columns use integer ten-thousandths of INR. The summary function sums before dividing by 10,000.|
|aggregates/audience.parquet|each selectable scope and first matching week|buyers, repeaters and next_week are distinct people. All and week 0 are explicit rollups. Select one matching scope, never add rollup rows to their components.|
|aggregates/hourly.parquet|selectable scope and local hour|cm_order in INR, rounded only for chart presentation. Fewer than five orders are suppressed. Use the ledger for all totals.|

The local fact uses DECIMAL INR, including four decimal places for contribution. Revenue minus rider and packaging is variable_cm. Deduct fixed_cost for allocated contribution. The post_orders view contains only deliveries since launch. Refund values are positive magnitudes, including zero when absent. The parameters table has one tariff and window row. The mart stores counts, GMV and pre-store contribution per person for comparisons. Pre-launch orders are all daytime. Active_fixed tracks the original order allocation.



## Decision outputs

|File|One row represents|How to interpret it|
|---|---|---|
|[Economics by band](reports/economics_bands.csv)|One post-launch day or night band|Money in INR. The `cm` field is `variable_cm` less the calendar charge. `cm_order` divides this difference by delivered orders. Rates ending in `_pct` use a 0–100 scale. `mean_minutes` is the total elapsed time divided by orders.|
|[Operating benchmarks](reports/operating_benchmarks.csv)|One city over eight post-launch weeks|Coverage divides night contribution before store costs by the full store bill. Additional orders are rounded up. Weeks covered counts weeks where that city's night contribution reached zero or more.|
|[Pricing scenarios](reports/pricing_scenarios.csv)|One city and one pricing policy|Assigned counts are per arm. Users, cost and observed contribution repeat across the two alternatives. Scenario contribution and interval limits are INR per city over the full eight weeks. Compare the alternatives without adding them.|
|[Waiver benchmark](reports/waiver_benchmark.csv)|The full assigned population in the post-launch period|Changes are free minus control, in INR per user. Required frequency equals paid contribution per user divided by free contribution per order. Both lifts are relative to paid frequency.|

Use complete nights across both arms for operating thresholds. A blank threshold means it is inapplicable or cannot be calculated. Daytime orders, individual hours and a single arm cannot independently cover a calendar defined for whole nights. Cash savings depend on the actual contract.
