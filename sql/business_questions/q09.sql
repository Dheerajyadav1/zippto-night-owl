SELECT band, 100.0*sum(refund)/sum(gmv) AS refund_pct
FROM post_orders GROUP BY band ORDER BY band;
