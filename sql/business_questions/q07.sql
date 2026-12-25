WITH costs AS (
 SELECT city, sum(nightly) AS total FROM fact_store_nights GROUP BY city
)
SELECT city, (sum(variable_cm)-max(total))/count(*) AS cm_per_order
FROM post_orders JOIN costs USING(city) WHERE band='Night'
GROUP BY city ORDER BY cm_per_order LIMIT 1;
