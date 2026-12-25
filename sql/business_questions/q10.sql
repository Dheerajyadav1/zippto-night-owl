SELECT count(*)-count(DISTINCT order_id) AS removed FROM raw_orders;
