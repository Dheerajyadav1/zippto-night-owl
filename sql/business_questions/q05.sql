SELECT band, 100.0*avg(on_time::INT) AS on_time_pct
FROM post_orders GROUP BY band ORDER BY band;
