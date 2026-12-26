import numpy as np
import pandas as pd
from src.benchmarks import operating_targets, price_scenarios
from src.paths import PUB, REP


def test_thresholds_reproduce_calendar_and_whole_orders(db):
    result = operating_targets(pd.read_parquet(PUB/"ledger.parquet")).set_index("city")
    independent = db.sql("""
      WITH calendar AS (
        SELECT city, count(*) AS exposure, sum(nightly) AS bill
        FROM fact_store_nights GROUP BY city
      )
      SELECT city, max(exposure) AS exposure, sum(variable_cm) / max(bill) AS ratio
      FROM post_orders JOIN calendar USING(city) WHERE band='Night' GROUP BY city
    """).df().set_index("city").loc[result.index]
    np.testing.assert_allclose(result.coverage_pct, 100 * independent.ratio)
    np.testing.assert_allclose(result.nights, independent.exposure)
    assert (result.additional_orders * result.variable_order + result.cm >= 0).all()
    assert ((result.additional_orders - 1) * result.variable_order + result.cm < 0).all()
    assert result.loc["Bengaluru","additional_orders"] == 361
    assert (result.coverage_pct < 100).all()


def test_policy_scenarios_are_separate_and_include_nonbuyers(db):
    p = price_scenarios(db)
    assert p.assigned.sum() == 42000 and len(p) == 8
    assert (p.low < p.scenario_cm).all() and (p.scenario_cm < p.high).all()
    for city, pair in p.groupby("city"):
        # Weight the two alternatives by actual assignment shares.
        assert pair.assigned.sum() == pair.users.iloc[0]
        mixed = np.average(pair.scenario_cm, weights=pair.assigned)
        np.testing.assert_allclose(mixed, pair.observed_cm.iloc[0], atol=.0001)
        paid = pair.query("arm == 'control'").iloc[0]
        assert (paid.low > 0) == (city == "Bengaluru")
    published = pd.read_csv(REP/"pricing_scenarios.csv")
    pd.testing.assert_frame_equal(published,p,check_dtype=False,atol=.000001)


def test_operating_weeks_and_extra_demand():
    frame = pd.read_csv(REP/"operating_benchmarks.csv").set_index("city")
    assert frame.weeks_observed.eq(8).all()
    assert frame.weeks_covered.sum() == frame.loc["Bengaluru","weeks_covered"] == 3
    z = operating_targets(pd.read_parquet(PUB/"ledger.parquet"),by=()).iloc[0]
    assert z.additional_orders == 12965
    assert abs(z.coverage_pct-69.356)<.01
