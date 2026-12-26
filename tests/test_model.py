import json
from decimal import Decimal

import duckdb
import numpy as np
import pandas as pd
import pytest

from src.answers import replicate
from src.audience import cohorts
from src.economics import scenario, summary
from src.forecasting import predict
from src.paths import PUB, RAW, REP, ROOT, SQL
from src.profiling import local_time


def test_clock_and_boundaries(db):
    stamps = pd.Series(
        [
            "2026-09-27T18:29:59Z",
            "2026-09-27T18:30:00Z",
            "2026-09-28 03:59:59",
            "2026-09-28 04:00:00",
        ]
    )
    placed = local_time(stamps)
    assert str(placed.iloc[1]) == "2026-09-28 00:00:00"
    assert db.sql("""SELECT bool_and(post=(placed>=TIMESTAMP '2026-09-28 00:00:00')
                  AND (band='Night')=(hour(placed)<4)) FROM fact_orders""").fetchone()[0]
    # Run the production order SQL over synthetic edge timestamps only.
    with duckdb.connect() as c:
        c.register("edge", placed.to_frame("placed"))
        c.execute("""CREATE TABLE kept AS SELECT 'o' AS order_id,'c' AS customer_id,'s' AS store_id,
        'r' AS rider_id,'City' AS canonical, placed, 100 AS gmv,0 AS discount,'' AS promo_code,
        0 AS delivery_fee,10 AS delivered_minutes,10 AS promised_minutes FROM edge;
        CREATE TABLE parameters AS SELECT DATE '2026-09-28' AS launch;
        CREATE TABLE fact_refunds(order_id VARCHAR,refund INTEGER);
        CREATE TABLE dim_experiment AS SELECT 'c' AS customer_id,'control' AS experiment_group;""")
        stmt = (
            (ROOT / "sql/model.sql")
            .read_text()
            .split("CREATE OR REPLACE TABLE fact_orders AS")[1]
            .split(";")[0]
        )
        assert c.sql(f"SELECT post,band,on_time FROM ({stmt}) ORDER BY placed").fetchall() == [
            (False, "Day", True),
            (True, "Night", True),
            (True, "Night", True),
            (True, "Day", True),
        ]


def test_dedup_and_exclusions(db):
    assert db.sql("SELECT count(*)-count(distinct order_id) FROM raw_orders").fetchone()[0] == 3702
    assert db.sql("""SELECT count(*)=316981 AND count(distinct order_id)=count(*)
                       FROM fact_orders""").fetchone()[0]
    assert not db.sql("""SELECT count(*) FROM raw_orders JOIN fact_orders USING(order_id)
                        WHERE is_test OR status<>'DELIVERED'""").fetchone()[0]


def test_city_and_foreign_keys(db):
    assert db.sql(
        "SELECT count(distinct city),count(distinct canonical) FROM raw_orders"
    ).fetchone() == (13, 4)
    for table, k in [
        ("dim_customers", "customer_id"),
        ("dim_stores", "store_id"),
        ("dim_riders", "rider_id"),
        ("dim_experiment", "customer_id"),
    ]:
        assert db.sql(f"SELECT count(distinct {k})=count(*) FROM {table}").fetchone()[0]
        assert not db.sql(
            f"SELECT count(*) FROM fact_orders ANTI JOIN {table} USING({k})"
        ).fetchone()[0]
    assert db.sql(
        "SELECT bool_and(o.city=s.city) FROM fact_orders o JOIN dim_stores s USING(store_id)"
    ).fetchone()[0]


def test_refund_grain(db):
    assert db.sql("""SELECT count(*)=10005 AND count(*)=count(distinct order_id) AND
                sum(refund)=(SELECT sum(refund) FROM fact_orders) FROM fact_refunds""").fetchone()[
        0
    ]
    assert db.sql("SELECT bool_and(refund>=0 AND refund<=gmv) FROM fact_orders").fetchone()[0]
    assert db.sql("SELECT sum(refund) FROM post_orders").fetchone()[0] == Decimal("1882781.03")


def test_ledger(db):
    assert db.sql("""SELECT count(*)=316981 AND count(distinct order_id)=count(*) AND
                bool_and(variable_cm=0.22*(gmv-discount)+fee-rider-7)
                FROM fact_order_economics""").fetchone()[0]
    assert db.sql(
        "SELECT count(*),sum(nightly),sum(idle_cost) FROM fact_store_nights"
    ).fetchone() == (896, 2060800, 0)
    assert db.sql(
        "SELECT sum(fixed_cost),sum(fixed_cost) FILTER(WHERE band='Day') FROM post_orders"
    ).fetchone() == (2060800, 0)
    assert db.sql("""SELECT bool_and(billed+idle_cost=nightly) FROM fact_store_nights
            JOIN (SELECT store_id,day,sum(fixed_cost) AS billed FROM post_orders GROUP BY ALL)
            USING(store_id,day)""").fetchone()[0]


def test_synthetic_idle_night():
    with duckdb.connect() as con:
        con.execute("""CREATE TABLE dim_stores AS SELECT 'x' AS store_id,'a' AS city, true AS night_enabled;
          CREATE TABLE parameters AS SELECT DATE '2026-09-28' AS launch,DATE '2026-09-29' AS last_day,2300 AS nightly;
          CREATE TABLE fact_orders AS SELECT 'x' AS store_id,DATE '2026-09-28' AS day,true AS post,'Night' AS band;""")
        sql = (ROOT / "sql/model.sql").read_text()
        calendar = sql[sql.index("CREATE OR REPLACE TABLE fact_store_nights") :].split(";")[0]
        con.execute(calendar)
        assert con.sql(
            "SELECT sum(nightly),sum(idle_cost),sum(orders) FROM fact_store_nights"
        ).fetchone() == (4600, 2300, 1)


def test_experiment(db):
    assert db.sql("""SELECT count(*),count(distinct customer_id),sum(all_orders=0),sum(night_orders=0)
                  FROM mart_experiment_users""").fetchone() == (42000, 42000, 4420, 33032)
    e = pd.read_csv(REP / "experiment_effects.csv").set_index("metric")
    row = e.loc["night_orders"]
    assert row.lift_pct == pytest.approx(100 * ((15754 / 21098) / (13589 / 20902) - 1))
    assert (
        e.loc["night_cm", "high"] < 0
        and e.loc["conversion_pct", "low"] < 0 < e.loc["conversion_pct", "high"]
    )
    assert np.isclose(
        e.loc["allocated_night_cm", ["control", "free_delivery"]].astype(float) @ [20902, 21098],
        -631513.4296,
    )


@pytest.fixture(scope="module")
def alternative():
    return replicate(
        {p.stem: pd.read_csv(p) for p in RAW.glob("*.csv")},
        json.loads((RAW / "cost_sheet.json").read_text()),
    )


@pytest.mark.parametrize("n", range(1, 13))
def test_question(db, n, alternative):
    q = (SQL / f"q{n:02d}.sql").read_text().strip()
    stored = json.loads((REP / "business_answers.json").read_text())[n - 1]
    assert q == stored["sql"]
    for row, expected, output in zip(
        db.sql(q).fetchall(), alternative[n - 1], stored["answer"], strict=True
    ):
        for x, y, z in zip(row, expected, output.values(), strict=True):
            if isinstance(x, str):
                assert x == y == z
            else:
                np.testing.assert_allclose([float(x), z], float(y), atol=1e-7, rtol=1e-12)


def test_published_slices(db):
    d = pd.read_parquet(PUB / "ledger.parquet")
    assert not {"customer_id", "order_id", "rider_id", "placed"}.intersection(d.columns)
    result = summary(d, ["city", "store_id", "wk", "band", "arm"])
    actual = db.sql("""SELECT city,store_id,wk,band,arm,count(*) AS orders,sum(gmv) AS gmv,
                    sum(variable_cm-fixed_cost) AS cm,sum(refund) AS refund,sum(on_time) AS on_time_orders
                    FROM post_orders GROUP BY ALL""").df()
    keys = ["city", "store_id", "wk", "band", "arm"]
    assert len(result) == len(actual)
    joined = result.merge(actual, on=keys, validate="1:1")
    assert len(joined) == len(actual)
    for k in ["orders", "gmv", "cm", "refund", "on_time_orders"]:
        np.testing.assert_allclose(joined[k + "_x"], joined[k + "_y"], atol=1e-7)
    n = summary(d[d.band == "Night"]).iloc[0]
    assert n.cm_order == pytest.approx(-21.521774515)
    assert n.break_even_orders == 42308 and scenario(n) == pytest.approx(n.cm)
    a = cohorts(
        pd.read_parquet(PUB / "audience.parquet"),
        dict(city="All", store_id="All", wk=0, band="Night", arm="All"),
    )
    assert (a.buyers.sum(), a.repeaters.sum()) == (8968, 7687)


def test_forecast_time_order():
    bt = pd.read_csv(REP / "backtest.csv", parse_dates=["date", "origin"])
    assert ((bt.date - bt.origin).dt.days == bt.horizon).all() and bt.horizon.min() > 0
    h = pd.read_csv(REP / "night_history.csv", parse_dates=["date"])
    for (model, date), g in bt.groupby(["model", "origin"]):
        train = h.loc[h.date <= date, "orders"].to_numpy()
        np.testing.assert_allclose(predict(train, len(g), model), g.prediction, rtol=1e-5)
    f = pd.read_csv(REP / "forecast_daily.csv", parse_dates=["date"])
    assert len(f) == 28 and f.date.min() > h.date.max()
    assert f.orders.sum() == pytest.approx(pd.read_csv(REP / "forecast_weekly.csv").orders.sum())
