# Night Owl decision benchmarks

**Recommendation.** Test paid delivery in Bengaluru first. Freeze expansion until measured night contribution covers the full store bill. Review avoidable costs and service coverage before changing hours or closing locations.

These are internal benchmarks from the supplied pilot. A threshold comes from the cost sheet, a comparison comes from an observed group and a scenario states its assumptions. No industry margin target or assessment score is assumed.

## 1. Can a store pay for its night shift?

|Market|Orders per store-night|Break-even|Store cost covered|Extra orders over eight weeks|Weeks covering the bill|
|---|---:|---:|---:|---:|---:|
|Bengaluru|44.96|46.57|96.54%|361|3 of 8|
|Mumbai|40.06|47.91|83.61%|1,759|0 of 8|
|Hyderabad|22.59|46.32|48.78%|5,315|0 of 8|
|Gurugram|23.39|48.23|48.49%|5,566|0 of 8|

The [operating table](reports/operating_benchmarks.csv) compares nightly demand with the INR 2,300 tariff divided by contribution per order before stores. A city covers the bill when that pre-store contribution reaches 100% of calendar cost. All 16 stores across 56 dates are charged.

The network needs 42,308 orders at the current pooled mix, 12,965 more than observed. Each city has different economics. Adding separate city gaps asks a different question because each city would have to cover its own bill. Operating thresholds are omitted on mixed day/night rows, individual hours and single experiment arms.

### What changes at store and hour level?

Only [SBEN01 in Bengaluru](reports/economics_stores.csv) covered the full charge over the eight weeks. Its cushion was just ₹637 on 2,588 deliveries. Reversing 22% of refunded GMV would turn that into a ₹6,753 loss. Confirm the returns policy before treating this store as proof that a rollout would work.

All four [night hours](reports/economics_hours.csv) had negative allocated contribution. From 03:00 to 04:00, the 2,963 deliveries generated ₹1,45,906 before store costs. With no demand shifting to other hours, an earlier close would need to save at least that much across the pilot to improve contribution. The supplied flat nightly tariff gives no such saving.

## 2. Does the waiver pay for additional orders?

|Night measure per assigned user|Paid control|Free delivery|Difference|
|---|---:|---:|---:|
|Order frequency|0.6501|0.7467|+0.0966|
|Contribution before stores|₹40.30|₹27.82|−₹12.48|
|Collected fees|₹16.25|₹0.00|−₹16.25|
|Other variable contribution|₹24.05|₹27.82|+₹3.78|

Compute differences before rounding. The [waiver calculation](reports/waiver_benchmark.csv) holds the free arm's contribution per order constant. Matching control requires 1.082 orders per assigned user, or **66.37% lift**. Actual lift was **14.85%**. This benchmark is about pricing at constant capacity. Store break-even is a separate test.

## 3. Could paid delivery work across a city?

|City|Observed night contribution|If all paid|95% interval for all paid|If all received the waiver|
|---|---:|---:|---:|---:|
|Bengaluru|−₹17,816|+₹75,430|₹42,428 to ₹1,08,432|−₹1,09,314|
|Mumbai|−₹84,422|−₹6,086|−₹36,905 to ₹24,733|−₹1,61,126|
|Hyderabad|−₹2,63,896|−₹2,10,871|−₹2,34,942 to −₹1,86,801|−₹3,16,978|
|Gurugram|−₹2,65,380|−₹2,26,502|−₹2,49,837 to −₹2,03,167|−₹3,04,977|

The [scenario table](reports/pricing_scenarios.csv) uses each city's arm mean before shared cost, including nonbuyers. Multiply by all city assignments and subtract one full calendar. Weight the two scenarios by actual assignment shares to reproduce observed margin. The test suite checks this identity for each city.

The nominal intervals scale the two-sided t interval for a single arm's user mean. They describe sampling uncertainty under stable response and capacity. They do not cover operational changes, congestion, attrition or seasonal shifts. These exploratory city estimates need confirmation. Even paid service in Mumbai could lose money. Bengaluru is the most defensible pilot.

## 4. Are night deliveries faster?

|Service measure|Day|Night|
|---|---:|---:|
|Promised minutes|10|15|
|Within promise, official Q5|66.58%|80.31%|
|Within a common 10 minutes|66.58%|28.35%|
|Mean delivery minutes|9.12|12.51|

The [service results](reports/economics_bands.csv) show different promises. Night met its own target more often but fewer than three in ten deliveries arrived within ten minutes. Use both measures as pilot guardrails.

## 5. What would change the decision?

- Reassess after four weeks of paid service. Require positive operating contribution over the pilot window and examine each week's result, on-time rate, 10-minute share, refunds and day activity against comparable sites.
- Treat the four-week window as an operational checkpoint. Plan sample size and follow-up before making claims about retention. Randomize future prices by user. Evaluate service availability by catchment with a separate comparison.
- Verify avoidable costs. The final hour has positive pre-store contribution and closing it need not reduce the flat nightly charge. Under a reversal of 22% of returned GMV, network loss rises from ₹21.52 to ₹24.36 per night order.
- Use forecast accuracy over the actual planning horizon. [Rolling validation](reports/forecast_scores.csv) favors seasonal naive over 28 days (5.39% versus 5.82% WAPE), while smoothing leads over seven days. Reforecast if service policy changes.

## Review standard

Use the [assessment checklist](CHECKLIST.md) and [verification record](FINAL_AUDIT.md) to trace the seven mandatory areas. Rerun the [benchmark tests](tests/test_benchmarks.py) with `python -m pytest -q tests/test_benchmarks.py`. This checks the financial identities, common time window, store thresholds, nonbuyer inclusion and scenario reconstruction.
