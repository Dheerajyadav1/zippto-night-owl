# Business answers | INR and IST

Independent Python checks use the last copy and an alternate timezone parser.

## Q1. How many delivered orders are there after cleaning (all 16 weeks)?

|     delivered |
|--------------:|
| 316981.000000 |

All weeks. All 16 weeks. Count final deliveries. Sets the activity base for pre/post comparisons.

Python check passed. Last copy per ID then remove tests and non-deliveries.

```sql
SELECT count(*) AS delivered FROM fact_orders;
```

## Q2. What is the net GMV (GMV minus refunds) by city since launch? Rank the cities.

| city      |         net_gmv |   position |
|:----------|----------------:|-----------:|
| Bengaluru | 32123771.740000 |          1 |
| Mumbai    | 29164027.490000 |          2 |
| Gurugram  | 17017372.660000 |          3 |
| Hyderabad | 16815852.520000 |          4 |

Since launch, IST. Rank sum of gross basket less linked returns by store city. Bengaluru leads net merchandise value.

Python check passed. Store mapping, match negative rows by suffix and sort net sums.

```sql
SELECT city, sum(gmv-refund) AS net_gmv,
       rank() OVER (ORDER BY sum(gmv-refund) DESC) AS position
FROM post_orders GROUP BY city ORDER BY position;
```

## Q3. What share of orders since launch are night orders (%)?

|   night_pct |
|------------:|
|   16.890391 |

Since launch, IST. Divide night deliveries by all deliveries. About one in six orders arrives in the night window.

Python check passed. Count IST hours 0 through 3 after explicit timezone parsing.

```sql
SELECT 100.0*count(*) FILTER (WHERE band='Night')/count(*) AS night_pct
FROM post_orders;
```

## Q4. What is the average order value (GMV) of night orders and of day orders since launch?

| band   |        aov |
|:-------|-----------:|
| Day    | 575.300771 |
| Night  | 475.075972 |

Since launch, IST. Mean gross basket within each band. Smaller night baskets earn less goods margin.

Python check passed. Total basket divided by delivery count.

```sql
SELECT band, avg(gmv) AS aov
FROM post_orders GROUP BY band ORDER BY band;
```

## Q5. What is the on-time % (delivered within the promised minutes) for night and for day orders since launch?

| band   |   on_time_pct |
|:-------|--------------:|
| Day    |     66.584016 |
| Night  |     80.312170 |

Since launch, IST. Share with elapsed minutes at or below each promise. Night meets its promises more often. Promise lengths differ.

Python check passed. Count rowwise comparisons in each band.

```sql
SELECT band, 100.0*avg(on_time::INT) AS on_time_pct
FROM post_orders GROUP BY band ORDER BY band;
```

## Q6. What is the contribution margin per order for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?

| band   |   cm_per_order |
|:-------|---------------:|
| Day    |      97.174278 |
| Night  |     -21.521775 |

Since launch, IST. Sum contribution before stores, subtract full calendar expense at night, divide by orders. Night loses money despite positive variable contribution.

Python check passed. Reprice by IST hour, use eligible store count times 56 dates.

```sql
WITH costs AS (SELECT sum(nightly) AS total FROM fact_store_nights)
SELECT band, (sum(variable_cm) -
       IF(band='Night', (SELECT total FROM costs), 0))/count(*) AS cm_per_order
FROM post_orders GROUP BY band ORDER BY band;
```

## Q7. Which city has the most negative contribution margin per night order?

| city      |   cm_per_order |
|:----------|---------------:|
| Hyderabad |     -52.143089 |

Since launch, IST. Rank night contribution after city fixed cost per delivery. Hyderabad has the largest loss per delivery.

Python check passed. Subtract enabled stores times dates and find minimum.

```sql
WITH costs AS (
 SELECT city, sum(nightly) AS total FROM fact_store_nights GROUP BY city
)
SELECT city, (sum(variable_cm)-max(total))/count(*) AS cm_per_order
FROM post_orders JOIN costs USING(city) WHERE band='Night'
GROUP BY city ORDER BY cm_per_order LIMIT 1;
```

## Q8. What is the night repeat rate: of customers with at least one night order since launch, what % placed 2 or more?

|   repeat_pct |
|-------------:|
|    85.715879 |

Since launch, IST. Share of unique night buyers with at least two such orders. Repeat is high among adopters. This conditions on buying.

Python check passed. Frequency counts above one divided by active night customers.

```sql
WITH buyers AS (
 SELECT customer_id, count(*) AS n FROM post_orders
 WHERE band='Night' GROUP BY customer_id
)
SELECT 100.0*avg((n>=2)::INT) AS repeat_pct FROM buyers;
```

## Q9. What is the refund rate (refunded GMV as % of GMV) for night and for day orders since launch?

| band   |   refund_pct |
|:-------|-------------:|
| Day    |     1.810398 |
| Night  |     2.718752 |

Since launch, IST. Divide linked refund amount by gross basket total in each band. A higher share of night basket value is returned.

Python check passed. Sum negative amounts attached by parent ID.

```sql
SELECT band, 100.0*sum(refund)/sum(gmv) AS refund_pct
FROM post_orders GROUP BY band ORDER BY band;
```

## Q10. How many duplicate order rows did you remove?

|     removed |
|------------:|
| 3702.000000 |

All raw rows. All raw events less unique event IDs, including refund copies. ID normalization prevents overstating demand.

Python check passed. Count repeated IDs in CSV order.

```sql
SELECT count(*)-count(DISTINCT order_id) AS removed FROM raw_orders;
```

## Q11. How many raw rows have timestamps stamped in UTC?

|      utc_rows |
|--------------:|
| 102224.000000 |

All raw rows. Count Z suffixes in untouched input. A clock error can shift both launch and cost hour.

Python check passed. Count legacy source rows after proving equivalence.

```sql
SELECT count(*) AS utc_rows FROM raw_orders WHERE utc;
```

## Q12. Experiment: how many night orders per assigned user did the free-delivery group and the control group place since launch, and what is the % lift?

|   free_delivery |   control |   lift_pct |
|----------------:|----------:|-----------:|
|        0.746706 |  0.650129 |  14.854998 |

Since launch, IST, all assignments. Average counts across all assigned users. Lift uses control as base. The waiver increases order volume. See the user-level margin test.

Python check passed. Map purchase counts onto assignments and replace missing with zero.

```sql
WITH rates AS (
 SELECT avg(night_orders) FILTER (WHERE arm='free_delivery') AS free_delivery,
        avg(night_orders) FILTER (WHERE arm='control') AS control
 FROM mart_experiment_users
)
SELECT *, 100.0*(free_delivery/control-1) AS lift_pct FROM rates;
```
