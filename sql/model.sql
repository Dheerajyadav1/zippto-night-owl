CREATE OR REPLACE TABLE raw_orders AS SELECT * FROM events;

CREATE OR REPLACE TABLE fact_refunds AS
SELECT order_id AS refund_id, left(order_id,length(order_id)-2) AS order_id,
       placed AS refund_time, -gmv::DECIMAL(12,2) AS refund
FROM returns_data;

CREATE OR REPLACE TABLE fact_orders AS
SELECT k.order_id, k.customer_id, k.store_id, k.rider_id, canonical AS city, placed,
       placed::DATE AS day, hour(placed) AS hr,
       CASE WHEN hour(placed)<4 THEN 'Night' ELSE 'Day' END AS band,
       placed>=launch AS post, 1+floor((placed::DATE-launch)/7)::INTEGER AS wk,
       gmv::DECIMAL(12,2) AS gmv, discount::DECIMAL(12,2) AS discount, promo_code,
       delivery_fee::DECIMAL(12,2) AS fee, coalesce(refund,0) AS refund,
       delivered_minutes::INTEGER AS elapsed_minutes, promised_minutes::INTEGER AS promise,
       delivered_minutes<=promised_minutes AS on_time, experiment_group AS arm
FROM kept k
JOIN dim_experiment USING(customer_id)
LEFT JOIN fact_refunds USING(order_id)
CROSS JOIN parameters;

CREATE OR REPLACE TABLE fact_store_nights AS
WITH calendar AS (
 SELECT store_id, city, d::DATE AS day, nightly,
        1+((d::DATE-launch)//7) AS wk
 FROM dim_stores CROSS JOIN parameters,
      generate_series(launch,last_day,INTERVAL 1 DAY) t(d)
 WHERE night_enabled
), totals AS (
 SELECT store_id,day,count(*) AS orders FROM fact_orders
 WHERE post AND band='Night' GROUP BY ALL
)
SELECT c.*, coalesce(orders,0) AS orders,
       CASE WHEN orders IS NULL THEN nightly ELSE 0 END AS idle_cost
FROM calendar c LEFT JOIN totals USING(store_id,day);

-- Split in 0.0001 INR units. Assign the remainder in stable order ID order.
CREATE OR REPLACE TABLE fact_order_economics AS
WITH priced AS (
 SELECT o.*, rate*(gmv-discount)+fee AS revenue, pack AS packaging,
        rider_cost_per_order::DECIMAL(10,2) AS rider, orders,
        (p.nightly*10000)::BIGINT AS units,
        row_number() OVER(PARTITION BY o.store_id,o.day,band ORDER BY order_id) AS seq
 FROM fact_orders o JOIN rider_rates r ON o.hr=r.hour
 CROSS JOIN parameters p
 LEFT JOIN fact_store_nights s ON o.day=s.day AND o.store_id=s.store_id AND o.band='Night'
)
SELECT * EXCLUDE(orders,units,seq), revenue-packaging-rider AS variable_cm,
       CASE WHEN band='Night' THEN
         (units//orders + IF(seq<=units%orders,1,0))*0.0001
       ELSE 0 END AS fixed_cost
FROM priced;

CREATE OR REPLACE VIEW post_orders AS SELECT * FROM fact_order_economics WHERE post;

CREATE OR REPLACE TABLE mart_experiment_users AS
SELECT x.customer_id, x.experiment_group AS arm, c.city,
       (launch-c.signup_date::DATE) AS tenure,
       count(o.order_id) FILTER (WHERE NOT post) AS pre_orders,
       coalesce(sum(gmv) FILTER (WHERE NOT post),0) AS pre_gmv,
       count(o.order_id) FILTER (WHERE post) AS all_orders,
       coalesce(sum(gmv) FILTER (WHERE post),0) AS all_gmv,
       coalesce(sum(variable_cm) FILTER (WHERE post),0) AS all_cm,
       count(o.order_id) FILTER (WHERE post AND band='Night') AS night_orders,
       coalesce(sum(gmv) FILTER (WHERE post AND band='Night'),0) AS night_gmv,
       coalesce(sum(variable_cm) FILTER (WHERE post AND band='Night'),0) AS night_cm,
       coalesce(sum(fixed_cost),0) AS active_fixed
FROM dim_experiment x JOIN dim_customers c USING(customer_id)
CROSS JOIN parameters LEFT JOIN fact_order_economics o ON o.customer_id=x.customer_id
GROUP BY ALL;
