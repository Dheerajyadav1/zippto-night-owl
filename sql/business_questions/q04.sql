SELECT band, avg(gmv) AS aov
FROM post_orders GROUP BY band ORDER BY band;
