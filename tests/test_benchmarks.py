import numpy as np
import pandas as pd

from src.benchmarks import operating_targets, price_scenarios
from src.paths import PUB, REP


def test_thresholds_reproduce_calendar_and_whole_orders(db):
    result = operating_targets(pd.read_parquet(PUB / "ledger.parquet")).set_index("city")
    independent = (
        db.sql("""
      WITH calendar AS (
        SELECT city, count(*) AS exposure, sum(nightly) AS bill
        FROM fact_store_nights GROUP BY city
      )
      SELECT city, max(exposure) AS exposure, sum(variable_cm) / max(bill) AS ratio
      FROM post_orders JOIN calendar USING(city) WHERE band='Night' GROUP BY city
    """)
        .df()
        .set_index("city")
        .loc[result.index]
    )
    np.testing.assert_allclose(result.coverage_pct, 100 * independent.ratio)
    np.testing.assert_allclose(result.nights, independent.exposure)
    assert (result.additional_orders * result.variable_order + result.cm >= 0).all()
    assert ((result.additional_orders - 1) * result.variable_order + result.cm < 0).all()
    assert result.loc["Bengaluru", "additional_orders"] == 361
    assert (result.coverage_pct < 100).all()


def test_policy_scenarios_are_separate_and_include_nonbuyers(db):
    p = price_scenarios(db)
    assert p.assigned.sum() == 42000 and len(p) == 8
    assert (p.low < p.scenario_cm).all() and (p.scenario_cm < p.high).all()
    for city, pair in p.groupby("city"):
        # Weight the two alternatives by actual assignment shares.
        assert pair.assigned.sum() == pair.users.iloc[0]
        mixed = np.average(pair.scenario_cm, weights=pair.assigned)
        np.testing.assert_allclose(mixed, pair.observed_cm.iloc[0], atol=0.0001)
        paid = pair.query("arm == 'control'").iloc[0]
        assert (paid.low > 0) == (city == "Bengaluru")
    published = pd.read_csv(REP / "pricing_scenarios.csv")
    pd.testing.assert_frame_equal(published, p, check_dtype=False, atol=0.000001)


def test_operating_weeks_and_extra_demand():
    frame = pd.read_csv(REP / "operating_benchmarks.csv").set_index("city")
    assert frame.weeks_observed.eq(8).all()
    assert frame.weeks_covered.sum() == frame.loc["Bengaluru", "weeks_covered"] == 3
    z = operating_targets(pd.read_parquet(PUB / "ledger.parquet"), by=()).iloc[0]
    assert z.additional_orders == 12965
    assert abs(z.coverage_pct - 69.356) < 0.01


def test_common_promise_uses_all_deliveries(db):
    grouped = pd.read_parquet(PUB / "ledger.parquet").groupby("band").sum(numeric_only=True)
    rows = db.sql("""
        WITH source AS (
          SELECT DISTINCT order_id, delivered_minutes FROM raw_orders
          WHERE status='DELIVERED' AND NOT is_test
        )
        SELECT band, count(*), sum(delivered_minutes<=10), sum(delivered_minutes)
        FROM post_orders JOIN source USING(order_id) GROUP BY band
    """).fetchall()
    for band, delivered, ten, minutes in rows:
        assert grouped.loc[band, "orders"] == delivered
        assert grouped.loc[band, "minutes_sum"] == minutes
        assert grouped.loc[band, "within_ten"] == ten
    assert grouped.loc["Night", "within_ten"] == 8319
    assert grouped.loc["Night", "on_time_orders"] == 23566


def test_waiver_threshold_matches_control(db):
    from src.benchmarks import waiver_benchmark

    b = waiver_benchmark(db).iloc[0]
    arms = (
        db.sql("""SELECT arm, avg(night_cm) AS cm, avg(night_orders) AS freq
                     FROM mart_experiment_users GROUP BY arm""")
        .df()
        .set_index("arm")
    )
    expected = arms.loc["control", "cm"]
    free_unit = arms.loc["free_delivery", "cm"] / arms.loc["free_delivery", "freq"]
    np.testing.assert_allclose(b.needed_orders_per_user * free_unit, expected)
    np.testing.assert_allclose(b.fee_change, -25 * arms.loc["control", "freq"])
    np.testing.assert_allclose(
        b.fee_change + b.other_variable_change, arms.loc["free_delivery", "cm"] - expected
    )
    np.testing.assert_allclose(b.needed_lift_pct, 66.365996, atol=1e-5)


def test_positive_store_needs_no_extra_volume():
    d = pd.read_parquet(PUB / "ledger.parquet")
    g = operating_targets(d, by=["store_id"]).set_index("store_id")
    assert g.loc["SBEN01", "additional_orders"] == 0
    assert g.loc["SBEN01", "volume_change_pct"] == 0


def test_no_operating_threshold_from_partial_allocations():
    from src.economics import summary

    ledger = pd.read_parquet(PUB / "ledger.parquet")
    assert pd.isna(summary(ledger).iloc[0].break_even_orders)
    group = ledger.query("arm == 'free_delivery' and band == 'Night'")
    assert pd.isna(summary(group).iloc[0].orders_per_night)
    assert summary(ledger, ["arm", "band"]).break_even_orders.isna().all()
    assert summary(ledger, ["band"]).set_index("band").loc["Night", "break_even_orders"] == 42308
