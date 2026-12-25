WITH costs AS (SELECT sum(nightly) AS total FROM fact_store_nights)
SELECT band, (sum(variable_cm) -
       IF(band='Night', (SELECT total FROM costs), 0))/count(*) AS cm_per_order
FROM post_orders GROUP BY band ORDER BY band;
