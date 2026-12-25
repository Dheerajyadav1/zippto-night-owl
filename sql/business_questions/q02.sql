SELECT city, sum(gmv-refund) AS net_gmv,
       rank() OVER (ORDER BY sum(gmv-refund) DESC) AS position
FROM post_orders GROUP BY city ORDER BY position;
