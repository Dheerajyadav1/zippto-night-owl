# Night Owl walkthrough guide

Use these as rehearsal notes. Open the project, reproduce the outputs and put the explanation in your own words. Be clear that Codex implemented the analysis with AI assistance. Never claim personal validation you have not performed.

## 60-second introduction

Zippto needed to decide whether to keep grocery stores open from midnight to four and whether free delivery would help. I separated the economics of running stores from the effect of waiving fees. The project reconciles 340,249 raw records into 316,981 completed deliveries, then builds an eight-week store calendar and measures the fee experiment across all 42,000 assignments. Night orders generated about 49 rupees each before store expense but lost 21.52 rupees after it. Free delivery lifted orders per user by almost 15 percent while cutting night contribution by 12.48 rupees per assignment. My recommendation is to freeze expansion, end the blanket waiver and retest paid service in the strongest locations. The experiment answers the pricing question. We still need a separate test of service access and longer-term retention.

## Three-minute explanation

**Opening and design, about 40 seconds.** The CFO cares about operating losses. Growth cares about repeat shopping. Both observations can be true. I use operating contribution as the financial measure and orders per assigned user as the primary engagement measure. The source covers eight weeks before launch and eight after it. The pipeline uses Pandas to validate events, DuckDB and SQL to calculate order economics, and aggregate Parquet files to drive Streamlit. The CFO memo and dashboard use those same results.

**Data, about 40 seconds.** The key difficulty is that an order ID can appear twice with different city spellings or clocks. Only 1,133 copies matched every field. After converting marked timestamps to IST and validating aliases against stores, the full event ID identifies 3,702 extra rows. The process removes tests and cancellations and attaches 10,005 refund events to the original deliveries. A refund processed after midnight can still belong to a daytime purchase. The model checks the link and the amounts before calculating net GMV.

**Economics, about 45 seconds.** The cost sheet gives Zippto 22 percent of the basket after discount, plus fees. It pays for riders, packaging and every enabled store-night. There were 16 enabled stores and 56 nights. Charging the full calendar gives a bill of 20.608 lakh rupees. The observed volume was 32.75 orders per store-night, while the business needed 47.22 at the current mix. Bengaluru lost only 1.77 rupees per order. Hyderabad lost 52.14. I would treat the two cities differently and check what expense closing a location actually saves.

**Evidence and decision, about 55 seconds.** The experiment starts with every assigned user. Even the 4,420 users who placed no orders after launch count. Free delivery raised night frequency from 0.650 to 0.747 per person, but conversion moved only 0.35 percentage points and its interval includes zero. The offer reduced night variable contribution by 12.48 rupees per assignment. The early frequency advantage faded by week eight. The high repeat rate among people who chose night delivery does not establish long-term growth. Stop the broad subsidy. Test a smaller paid pilot, measure contribution after costs and track service and day purchases. Use a store-level access test for the separate question of whether opening overnight creates lasting demand.

## 20-minute route

|Minutes|Open|What to explain|
|---|---|---|
|0-2|CFO memo, Executive Overview|State the decision, night loss and fee trade-off.|
|2-5|reports/data_quality_audit.csv, notebook|Walk through disjoint removals and overlapping flags. Show UTC rollover.|
|5-8|sql/model.sql, Q2 and Q6|Trace one refund and explain the complete store calendar.|
|8-10|Unit Economics|Select Night, compare Bengaluru with Hyderabad, drill into SBEN01 and move demand to +20%. Reset.|
|10-14|Experiment Analysis|Show both denominators, balance, frequency lift, the fee gap and weekly decay. Explain why the paid scenario needs a pilot.|
|14-16|Customer Behaviour|Distinguish Q8 from assigned repeat. Explain selection and missing follow-up.|
|16-17|Forecast & Guided Q&A|Show rolling origins and why the forecast repeats. Ask an unsupported question.|
|17-19|AI_USAGE.md, tests|Explain the actual QA validation error. Run one query and show its independent check.|
|19-20|CFO memo|Name the decision gate, remaining uncertainty and what evidence would change the decision.|

## Questions to rehearse

### Architecture and data

**1. What is the business decision?**

Decide whether overnight service can cover its operating expenses and whether a delivery-fee waiver improves value. The two decisions have different cost bases. A fee change can alter revenue while the store remains open either way.

**2. Why Pandas and DuckDB together?**

Pandas makes clock parsing, field inspection and exception checks easy to read. DuckDB makes the calendar, joins and grouped answers explicit in SQL. Local execution fits 340,249 events without a database server.

**3. What is grain?**

Grain tells you what one row represents. In fact_orders one row is a delivered order. In fact_store_nights it is one enabled store on one date. Joining the full cost to every order without allocation would multiply that cost.

**4. How do the files connect?**

Orders point to customer, store and rider dimensions. Assignments join on customer_id. Rider rates join on local hour. A refund event points to a delivery once the terminal -R is removed. There is no separate promo-funding table.

**5. Why Parquet?**

Columnar files preserve data types and compress repeated values well. The app reads grouped amounts and exact audience counts. This keeps customer-level history local and avoids recalculating every join on each widget click.

**6. How do you reproduce the work?**

Install requirements-dev.txt in a Python 3.12 environment, place the nine v1.1 files in Data and run python run_pipeline.py. Then run python -m pytest and streamlit run app.py. An existing release can display its grouped results without raw files.

### Cleaning

**7. How do you get 316,981 deliveries?**

Start at 340,249 events. Subtract 3,702 repeated IDs, 900 remaining tests, 10,005 refund events and 8,661 remaining cancellations. Removing refunds from the order count leaves their linked amounts available for net GMV.

**8. Why do only 1,133 exact repeats matter?**

That is the count an all-column duplicate check finds. The other 2,569 extra events have spelling or clock differences. Compare canonical business fields first and fail if repeated IDs disagree economically.

**9. Could the first copy be unreliable?**

The pipeline proves equivalence after normalization before keeping the first copy. The independent check uses the last copy. Conflicting status, amount or time should trigger review instead of an arbitrary first-row choice.

**10. How do you detect UTC?**

Count the raw Z suffix before any filtering. All 102,224 flagged events match legacy_pos. Localize the unmarked app events as IST under the supplied mixed-clock description. A separate parser adds explicit +05:30 offsets.

**11. Which orders cross the launch boundary?**

27 September at 18:30:00 UTC becomes 28 September at 00:00 IST and is included. One second earlier stays before launch. Exactly 03:59:59 IST is night and 04:00 is day. The test fixture feeds those times through the production classification SQL.

**12. How did you normalize cities?**

Use a verified alias map, then compare against the cities of stores, riders and customers. BLR and Bangalore map to Bengaluru, Bombay to Mumbai, Gurgaon to Gurugram and Hyd to Hyderabad. A raw alias on 102,359 rows required normalization.

**13. What did the unmatched customer mean?**

All 917 raw unmatched customer events were flagged tests. After duplicate removal only 900 tests remained. A missing real customer would halt the pipeline because it could distort the assignment denominator.

**14. Are missing values automatically bad?**

No. A blank promo is expected when the recorded discount is zero. The 18,921 missing delivery times occur outside delivered events. Imputing a time would create false service performance.

**15. How do you prevent refund duplication?**

First deduplicate full event IDs, including refund suffixes. Check a unique delivered parent with matching store and customer and an amount no higher than gross GMV. Attach the magnitude once. The sum after the join must equal the separate refund ledger.

**16. Why keep refunds recorded after the end date?**

The cohort is based on purchase date. Thirty-six later credits refer to included deliveries. Keep known credits and acknowledge that recent purchases can still have incomplete future return history.

**17. What about unusually large baskets?**

The raw delivered GMV interquartile-range rule flags 10,901 rows. A statistical flag alone does not demonstrate a recording error. The pipeline checks signs, discount limits and links, retaining legitimate large purchases.

### SQL and unit economics

**18. Explain Q2 without SQL jargon.**

Take each delivered order after launch and subtract its linked refund. Sum by clean city and rank those sums from highest to lowest. Bengaluru leads with INR 32,123,771.74. This is merchandise value. Zippto realizes only the specified share plus fees.

**19. What makes Q5 tricky?**

Compare each delivery with its own promise using less than or equal. Night met 80.31% and day 66.58%. The respective promises were 15 and 10 minutes. A better promise-hit rate cannot tell us which service was physically faster.

**20. What is the difference between Q8 and Q9?**

Q8 counts people. Among 8,968 night buyers, 7,687 ordered at least twice. Q9 weights currency. Returned GMV divided by gross GMV was 2.72% at night and 1.81% during the day.

**21. How does Q6 calculate margin?**

First calculate order revenue minus rider and package cost. Sum that contribution within each band. Subtract the entire calendar cost once from night service and divide each band's result by its own number of deliveries.

**22. Give a worked financial example from the results.**

Night GMV was INR 13,940,154.26. Subtract discounts of 318,078.94, multiply by 0.22 and add fees of 339,725 to get revenue of 3,336,581.5704. Riders cost 1,701,894 and packaging 205,401. That leaves 1,429,286.5704 before stores. After 2,060,800 in fixed charges the loss is 631,513.4296. Divide by 29,343 for -21.52.

**23. Why avoid another discount subtraction?**

Discount already reduces the base to which 22% applies. Subtracting the promo face value again would charge Zippto twice. The documents do not identify a separate funded subsidy.

**24. Why are refunds outside the headline margin?**

The explicit revenue formula uses GMV, discount and fee. The questions separately define net GMV. Applying the stated formula literally gives -21.52. Reversing 22% of refunded GMV gives -24.36. Finance must determine which recovery assumption applies in practice.

**25. What if a store has zero orders?**

Create 16 times 56 rows before joining demand. With no order, that store-night still costs INR 2,300 and no per-order ratio exists for that cell. All real nights were active. A synthetic two-night fixture confirms one idle night still costs money.

**26. How do you allocate fractions exactly?**

Express the nightly bill in units of 0.0001 rupee. Integer division gives a common share and a remainder. Give one extra unit to the first few order IDs in a stable order. Check the full store-date bill before reporting.

**27. How do you avoid wrong totals when filtering?**

Allocate once on the unfiltered store-date. Sum matching portions when users change hours, weeks or arms. For an idle night, split into four hours and two groups. Group shares are descriptive. Withdrawing the offer alone would not save those shared costs.

**28. How do you compute break-even?**

Divide the nightly INR 2,300 by the unrounded contribution per order before fixed cost. The threshold is 47.22 versus 32.75 observed. Across the whole period use the ceiling of 2,060,800 divided by variable contribution per order to obtain 42,308 deliveries.

**29. Which city looks best and which looks worst?**

Bengaluru lost INR 1.77 per delivery and Hyderabad lost 52.14. Gurugram had a slightly greater total loss than Hyderabad. Q7 ranks per order, so keep the denominator explicit.

**30. Can Zippto close the last hour to save money?**

03:00 had only 2,963 deliveries but earned INR 49.24 each before stores. The contract charges by night. If no fixed expense disappears, closing the hour removes positive contribution.

**31. Why could SBEN01 still be risky?**

It earned only about INR 637 across 56 nights, or INR 0.25 per delivery. Small changes in refunds, rider cost or demand could erase that. Recheck across more periods and alternative cost treatment.

### Experiment and causal judgment

**32. What is intention to treat?**

Analyze every person in the group originally assigned to them. A customer who never ordered contributes zero purchases and zero purchase revenue. Restricting to buyers would allow treatment to change who enters the comparison.

**33. Explain Q12 in plain English.**

Sum night orders in each assignment arm, including people with none. Divide 15,754 by 21,098 for free delivery and 13,589 by 20,902 for control. Divide the first rate by the second and subtract one. The relative change is 14.85%.

**34. How did you check randomization?**

The two arms cover all 42,000 unique customers. A chi-square test of the proposed 50/50 split gives p = 0.339. City mix gives p = 0.492. The largest absolute standardized mean difference is 0.026. Nothing here suggests a large measured imbalance, but unobserved features remain possible.

**35. What does standardized mean difference mean?**

Subtract the control mean from the treatment mean and divide by a common spread, here the square root of the average of the two variances. It places rupees, counts and tenure on a comparable scale. For example, pre-launch frequency has SMD around -0.002.

**36. What is treatment crossover?**

A customer assigned to one offer receives the other. Delivered night orders show zero fee in the free arm and INR 25 in control, with no exceptions. Without impression logs we cannot confirm what every nonbuyer saw.

**37. Why compare users instead of individual orders?**

The same person can generate many correlated orders. Counting each as an independent participant can give unrealistically narrow intervals. Aggregate to one observation per assigned user before comparing means.

**38. What is the difference between statistical and business significance?**

Statistical significance measures how inconsistent the observed gap is with a null model. Business significance asks whether the size and direction justify a decision. Night frequency increased very clearly, yet average night contribution declined by INR 12.48 per assignment.

**39. How should I describe a 95% confidence interval?**

Under repeated samples satisfying the assumptions, the procedure would cover the target difference about 95% of the time. The night variable contribution interval is -14.16 to -10.80 rupees. It excludes zero and all its values imply a short-run loss from the waiver.

**40. Did free delivery bring in more people?**

Conversion was 21.18% in control and 21.53% in treatment. The difference of 0.35 percentage points has an interval from -0.43 to +1.14. More activity is clearer than a broader user base. Do not call a nonsignificant difference proof of equality.

**41. Why different tests?**

A purchaser flag is binary and supports a two-proportion z test. Welch compares user averages without requiring equal group variances. AOV is a ratio of two related totals. A whole-user bootstrap preserves that relationship.

**42. Explain the bootstrap like a recipe.**

Draw 20,902 control users and 21,098 free users with replacement within each arm. Bring each selected person's GMV and order count together. Recalculate both AOVs and their difference. Repeat 2,500 times with seed 92826. The central 95% of differences runs from about -4.13 to +6.29 rupees.

**43. Why are there multiple margin effects?**

The night variable effect is -12.48. After distributing shared fixed charges the descriptive gap is -19.17. At unchanged store capacity, the incremental effect is best measured before shared charges. All-hours variable contribution includes daytime behavior and changed by -7.47.

**44. How do you check novelty?**

Weekly frequency lift went from 36.57% to roughly zero. Compare each person's late four-week average to their early four-week average and compare these changes across groups. The gap shrank by 0.0119 weekly orders per assignment. This preserves repeated measurements within users.

**45. Does night service improve retention?**

The 85.72% repeat figure describes selected adopters. Night buyers started with slightly more day activity. Their relative daytime change was about -0.053 orders in eight weeks. Neither result identifies what would have happened without night access. Longer follow-up and a randomized access comparison would help.

**46. Are all p-values equally persuasive?**

No. Testing many secondary metrics raises the risk of false positives. The study prioritizes night frequency and pre-store night contribution retrospectively. Treat other tests as exploratory and pre-register primary endpoints in a follow-up.

### Dashboard, forecast and AI

**47. How do filters preserve repeat rates?**

The audience file contains exact counts for every allowed scope. The app looks up the matching combination of city, store, band, week and arm. Weekly distinct counts cannot be summed safely because one person can buy in multiple weeks.

**48. Explain a cohort.**

A cohort groups buyers by first matching purchase week. The next-week share uses that same buyer base. Week eight has no observed following week. A single-week selection also lacks follow-up, so the app displays unobserved instead of zero.

**49. Why keep the experiment page separate?**

Filtering to a single arm removes the counterfactual. Conditioning on a purchasing store also drops nonbuyers. The full-study page uses every original assignment in both groups, while operational views support single-group exploration.

**50. How did you choose the forecast?**

Compare each candidate using three 28-day holdouts after 14, 21 and 28 training days. Seasonal naive had 5.39% weighted absolute percentage error versus 5.82% for additive smoothing. It repeats the final week, 3,538 orders, four times. The seven-day ranking differed, so match validation to the decision horizon.

**51. What do MAE and WAPE mean?**

MAE averages the size of daily misses, ignoring direction. For seasonal naive it was 27.67 orders on the 28-day folds. WAPE divides total absolute misses by total actual orders. Using the same dates lets the models compete on equal terms.

**52. What prevents forecast leakage?**

Slice training strictly before each holdout. The tests rebuild each prediction from that earlier prefix. The three four-week windows overlap, so the 3,307 to 3,769 weekly range is for planning. It lacks a guarantee of future coverage.

**53. How does Ask the Data work?**

It recognizes Q1 through Q12, the official question wording and four approved topic patterns. It reads precomputed tables and displays the matching query or metric. For example, midnight leads night demand with 12,281 deliveries. Unsupported or ambiguous input gets an explicit limitation. User text is never sent to SQL or a remote model.

**54. Give a genuine example where AI got something wrong.**

The generated audit first rejected all excessive discounts, halting on QA records. Grouping by the test flag and status showed exactly 163 delivered and eight cancelled exceptions, all QA. The fix permits those only during raw inspection, removes tests once and still fails on any real violation.

**55. How would you know if the recommendation should change?**

A paid pilot should cover the full scheduled cost and preserve service quality. Track repeat behavior after the incentive ends. Strong incremental lifetime contribution or a verifiable reduction in fixed cost could justify wider coverage. Avoid projecting the unchanged-policy forecast into a new pricing scheme.

### Using the benchmarks in a decision

**56. Why pick Bengaluru when all cities lost money?**

Bengaluru covered 96.54% of its store bill and broke even in three of eight weeks. It needs about 3.58% more orders at the same mix, or 361 whole orders in eight weeks. Coverage and growth use different denominators. Divide the shortfall by the total bill to get 3.46% uncovered. Divide it by current pre-store contribution to get the 3.58% growth requirement. Only SBEN01 finished above zero, by just ₹637. The margin of safety is small.

**57. Where does the 66.37% lift threshold come from?**

Control earned about ₹40.30 per assigned user before stores. The free arm earned about ₹37.26 per order. Divide the first number by the second to get about 1.082 orders per user. Compare this with 0.6501 in control. The required increase exceeds the measured 14.85%. This holds free-order economics constant and answers a different question from store break-even.

**58. How can you defend an all-paid estimate if some people actually had free delivery?**

In Bengaluru, calculate the average pre-store contribution of the 7,119 users assigned to pay, keeping zeroes. Multiply it by all 14,374 assigned users and subtract ₹5,15,200 for 224 store-nights. The result is a modeled ₹75,430 surplus. The same calculation with the other arm represents a universal waiver. Weight the two results by 7,119 and 7,255 respectively, then divide by 14,374. This recovers the observed ₹17,816 loss.

**59. Does the Bengaluru interval guarantee a profit?**

No. The nominal 95% interval of ₹42,428 to ₹1,08,432 reflects sampling uncertainty in the paid arm's user average, scaled to the city and reduced by the known store cost. It assumes unchanged behavior and capacity. It excludes future shocks and has no adjustment for choosing among four cities. Mumbai's corresponding interval crosses zero. Test the recommendation before expanding.

**60. Why keep two service metrics and leave some targets blank?**

Q5 compares each delivery with its own promise. Night met a 15-minute promise 80.31% of the time. At the same 10-minute cutoff used by day, night reached only 28.35% against 66.58% by day. A fair comparison needs a common standard. The same principle applies to cost coverage. Combining all-hours orders with only night charges inflates utilization. A single experiment arm or a single hour represents only a share of that bill, so it cannot establish a whole-store threshold.

## Rapid follow-ups and mistakes to avoid

- **What if Finance subtracts returns?** Show the INR -24.36 scenario and explain that the rollout decision survives this sensitivity.
- **What if management insists on a 20% volume bump?** Move the slider with store cost unchanged first. Then reduce fixed cost by 20%. Only the combined scenario in that pair reaches a surplus of about INR 66,504.
- **Why not just turn off the worst hour?** Ask what cost actually disappears. The last hour still covers rider and package expense.
- **What would improve the next trial?** Randomize site access across comparable catchments, plan statistical power for site clustering, and measure margin, retention and spillovers for longer.
- **Avoid** adding diagnostic flags together, equating GMV with revenue, treating a refund as an order, mixing percentage points with relative lift, or labelling allocated cost as incremental.
- **Avoid** calling the forecast a promise, claiming the full study randomized opening hours, or overstating what an AI-generated test proves. Show the source definition and the independent check.
