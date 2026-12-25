# Order audit | v1.1

340,249 raw rows become 316,981 deliveries. Only the following removals add together.

| issue            |   affected |   before |   after | detection                           | impact_and_decision                                          | validation   |
|:-----------------|-----------:|---------:|--------:|:------------------------------------|:-------------------------------------------------------------|:-------------|
| Duplicate events |       3702 |   340249 |  336547 | Repeated full event ID including -R | Keep first after proving equivalent IST and canonical fields | PASS         |
| Test events      |        900 |   336547 |  335647 | Test events among survivors         | Exclude QA before status filters                             | PASS         |
| Refund events    |      10005 |   335647 |  325642 | Refund events among survivors       | Move to linked ledger, never count as orders                 | PASS         |
| Cancellations    |       8661 |   325642 |  316981 | Cancellations among survivors       | No completed service. Exclude                                | PASS         |

## Diagnostics
Rows overlap outside the bridge. Before and after refer to the population at each check. PASS means the stated rule was verified. Nonzero counts include expected features. Dates use the purchase clock. The documented mixed clocks and Z/source agreement support treating unmarked app events as IST. No missing delivery times were imputed. Outlier flags are investigative only. See profile.csv for numeric distributions, nulls, unique values and date spans, and input_hashes.json for source identities.

| issue                            |   affected |   before |   after | detection                                                       | impact_and_decision                                                  | validation   |
|:---------------------------------|-----------:|---------:|--------:|:----------------------------------------------------------------|:---------------------------------------------------------------------|:-------------|
| customers                        |          0 |    42000 |   42000 | Repeated key or incomplete row                                  | Stop unsafe joins                                                    | PASS         |
| experiment_assignment            |          0 |    42000 |   42000 | Repeated key or incomplete row                                  | Stop unsafe joins                                                    | PASS         |
| stores                           |          0 |       28 |      28 | Repeated key or incomplete row                                  | Stop unsafe joins                                                    | PASS         |
| riders                           |          0 |      240 |     240 | Repeated key or incomplete row                                  | Stop unsafe joins                                                    | PASS         |
| cost_rider_by_hour               |          0 |       24 |      24 | Repeated key or incomplete row                                  | Stop unsafe joins                                                    | PASS         |
| customers unmatched              |        917 |   340249 |  340249 | customer_id absent from dimension                               | Allow only on flagged tests. Exclude at test step.                   | PASS         |
| experiment_assignment unmatched  |        917 |   340249 |  340249 | customer_id absent from dimension                               | Allow only on flagged tests. Exclude at test step.                   | PASS         |
| stores unmatched                 |          0 |   340249 |  340249 | store_id absent from dimension                                  | Allow only on flagged tests. Exclude at test step.                   | PASS         |
| riders unmatched                 |          0 |   340249 |  340249 | rider_id absent from dimension                                  | Allow only on flagged tests. Exclude at test step.                   | PASS         |
| UTC stamps                       |     102224 |   340249 |  340249 | Raw Z suffix before exclusions                                  | Shift to IST before selecting date or rider hour                     | PASS         |
| Date rollover                    |      10423 |   340249 |  340249 | Local vs raw calendar day                                       | Use IST, retain all                                                  | PASS         |
| stores city conflicts            |          0 |   340249 |  340249 | Mapped versus dimension city on real events                     | Stop conflicting attribution                                         | PASS         |
| customers city conflicts         |          0 |   340249 |  340249 | Mapped versus dimension city on real events                     | Stop conflicting attribution                                         | PASS         |
| riders city conflicts            |          0 |   340249 |  340249 | Mapped versus dimension city on real events                     | Stop conflicting attribution                                         | PASS         |
| City aliases                     |     102359 |   340249 |  340249 | Verified alias differs from store label                         | Consolidate city totals                                              | PASS         |
| Before signup                    |          0 |   340249 |  340249 | IST date before signup                                          | Flag impossible activity                                             | PASS         |
| Missing elapsed time             |      18921 |   340249 |  340249 | Null minutes                                                    | Outside delivery SLA population                                      | PASS         |
| Blank promo                      |     280899 |   340249 |  340249 | Missing code                                                    | Use actual discount once                                             | PASS         |
| Invalid money                    |        171 |   340249 |  340249 | Sign, zero GMV, excessive discount, nonzero refund fee/discount | Only QA rows violate. Exclude once at test step.                     | PASS         |
| High or low baskets              |      10901 |   321328 |  321328 | Delivered GMV beyond 1.5 IQR fences                             | Valid signs and no cap specified. Retain.                            | PASS         |
| Exact copies                     |       1133 |   340249 |  340249 | Equal across all CSV fields                                     | Subset of ID duplicates, do not subtract twice                       | PASS         |
| Duplicate events                 |       3702 |   340249 |  336547 | Repeated full event ID including -R                             | Keep first after proving equivalent IST and canonical fields         | PASS         |
| Test events                      |        900 |   336547 |  335647 | Test events among survivors                                     | Exclude QA before status filters                                     | PASS         |
| Refund events                    |      10005 |   335647 |  325642 | Refund events among survivors                                   | Move to linked ledger, never count as orders                         | PASS         |
| Cancellations                    |       8661 |   325642 |  316981 | Cancellations among survivors                                   | No completed service. Exclude                                        | PASS         |
| Orphan or inconsistent refunds   |          0 |    10005 |   10005 | Remove terminal -R and match delivery                           | Require unique parent, same customer and store, amount within basket | PASS         |
| Refund exceeds discounted basket |        275 |    10005 |   10005 | Amount above GMV less discount                                  | Within gross GMV. Keep recorded amount. Funding unknown.             | PASS         |
| Late refund dates                |         36 |    10005 |   10005 | Refund after study close                                        | Retain against original purchase date                                | PASS         |
| Final deliveries                 |     316981 |   316981 |  316981 | Remaining events                                                | One row per real delivery                                            | PASS         |
