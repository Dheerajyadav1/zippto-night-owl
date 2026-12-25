WITH rates AS (
 SELECT avg(night_orders) FILTER (WHERE arm='free_delivery') AS free_delivery,
        avg(night_orders) FILTER (WHERE arm='control') AS control
 FROM mart_experiment_users
)
SELECT *, 100.0*(free_delivery/control-1) AS lift_pct FROM rates;
