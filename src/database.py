"""Load validated events, build the physical model, enforce accounting identities."""

import duckdb

from .paths import DB, END, LAUNCH, LOCAL, ROOT
from .profiling import require


def build(frames, policy, raw, delivered, refunds):
    db = duckdb.connect(str(DB))
    db.execute("SET threads=4")
    names = dict(
        customers="dim_customers",
        stores="dim_stores",
        riders="dim_riders",
        experiment_assignment="dim_experiment",
        cost_rider_by_hour="rider_rates",
    )
    for source, name in names.items():
        db.register("incoming", frames[source])
        db.execute(f"CREATE OR REPLACE TABLE {name} AS FROM incoming")
        db.unregister("incoming")
    db.register("events", raw)
    db.register("kept", delivered)
    db.register("returns_data", refunds)
    db.execute(f"""
        CREATE OR REPLACE TABLE parameters AS
        SELECT DATE '{LAUNCH}' AS launch, DATE '{END}' AS last_day,
            {policy["gross_margin_on_goods"]}::DECIMAL(5,2) AS rate,
            {policy["packaging_cost_per_order"]}::DECIMAL(10,2) AS pack,
            {policy["night_store_cost_per_store_per_night_inr"]}::DECIMAL(10,2) AS nightly;
    """)
    db.execute((ROOT / "sql/model.sql").read_text())

    def guard(query, msg):
        require(db.execute(query).fetchone()[0], msg)

    guard(
        f"""SELECT count(*)=count(distinct order_id) AND count(*)={len(delivered)}
            AND sum(refund)=(SELECT sum(refund) FROM fact_refunds)
            AND min(day)=DATE '2026-08-03' AND max(day)=DATE '{END}'
            FROM fact_order_economics""",
        "Order or refund join",
    )
    guard(
        """SELECT count(*)=0 FROM post_orders
             WHERE promise<>IF(band='Night',15,10)""",
        "Promise windows differ from v1.1",
    )
    guard(
        """SELECT count(*)=0 FROM fact_order_economics
             WHERE band='Night' AND (NOT post OR fixed_cost IS NULL OR fixed_cost<=0)""",
        "Eligibility",
    )
    guard(
        """SELECT count(*)=0 FROM fact_store_nights s
        LEFT JOIN (SELECT store_id, day, sum(fixed_cost) AS billed FROM fact_order_economics
                   WHERE band='Night' GROUP BY ALL) b USING(store_id,day)
        WHERE coalesce(billed,0)+idle_cost<>nightly""",
        "Night allocation",
    )
    guard(
        """SELECT count(*)=(SELECT count(*) FROM dim_experiment)
        AND sum(night_orders)=(SELECT count(*) FROM post_orders WHERE band='Night')
        FROM mart_experiment_users""",
        "Assignment population",
    )
    for name in [
        *names.values(),
        "fact_refunds",
        "fact_orders",
        "fact_order_economics",
        "fact_store_nights",
        "mart_experiment_users",
    ]:
        db.table(name).write_parquet(str(LOCAL / f"{name}.parquet"), compression="zstd")
    return db
