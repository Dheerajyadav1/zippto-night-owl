SELECT 100.0*count(*) FILTER (WHERE band='Night')/count(*) AS night_pct
FROM post_orders;
