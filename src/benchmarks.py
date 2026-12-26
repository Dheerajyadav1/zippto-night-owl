"""Performance against real comparators from this pilot. No external targets."""

import numpy as np
import pandas as pd

from .economics import summary
from .paths import REP


def operating_targets(ledger, by=("city",)):
    """Thresholds assume observed unit economics and constant store coverage."""
    night = ledger.loc[ledger.band == "Night"]
    frame = summary(night, by)
    frame["coverage_pct"] = 100 * frame.variable_cm / frame.fixed_cost.replace(0, np.nan)
    frame["additional_orders"] = (frame.break_even_orders - frame.orders).clip(lower=0)
    frame["volume_change_pct"] = 100 * (
        frame.fixed_cost / frame.variable_cm.where(frame.variable_cm > 0) - 1
    ).clip(lower=0)
    return frame.sort_values("coverage_pct", ascending=False)


def price_scenarios(db):
    """Standardize each randomized arm to city population at the same calendar cost."""
    from scipy.stats import t

    cells = db.sql("""
        WITH arms AS (
          SELECT city, arm, count(*) AS assigned, avg(night_cm) AS contribution,
                 stddev_samp(night_cm) AS user_sd
          FROM mart_experiment_users GROUP BY city, arm
        ), calendar AS (
          SELECT city, sum(nightly) AS cost FROM fact_store_nights GROUP BY city
        ), observed AS (
          SELECT city, sum(variable_cm) AS actual_variable FROM post_orders
          WHERE band='Night' GROUP BY city
        )
        SELECT *, sum(assigned) OVER (PARTITION BY city)::BIGINT AS users
        FROM arms JOIN calendar USING(city) JOIN observed USING(city)
        ORDER BY city, arm
    """).df()
    # Each arm is an alternative for the entire city. Fixed cost is charged once.
    cells["observed_cm"] = cells.actual_variable - cells.cost
    cells["scenario_cm"] = cells.users * cells.contribution - cells.cost
    half = t.ppf(0.975, cells.assigned - 1) * cells.users * cells.user_sd / np.sqrt(cells.assigned)
    cells["low"], cells["high"] = cells.scenario_cm - half, cells.scenario_cm + half
    return cells[
        ["city", "arm", "assigned", "users", "cost", "observed_cm", "scenario_cm", "low", "high"]
    ]


def publish(db, ledger):
    targets = operating_targets(ledger)
    weeks = summary(ledger[ledger.band == "Night"], ["city", "wk"])
    counts = weeks.assign(covers=weeks.cm >= 0).groupby("city").covers.agg(["sum", "size"])
    targets["weeks_covered"] = targets.city.map(counts["sum"])
    targets["weeks_observed"] = targets.city.map(counts["size"])
    cols = [
        "city",
        "orders",
        "nights",
        "orders_per_night",
        "break_even_per_night",
        "coverage_pct",
        "volume_change_pct",
        "additional_orders",
        "cm",
        "weeks_covered",
        "weeks_observed",
    ]
    targets[cols].to_csv(REP / "operating_benchmarks.csv", index=False, float_format="%.6f")
    waiver_benchmark(db).to_csv(REP / "waiver_benchmark.csv", index=False, float_format="%.10f")
    price_scenarios(db).to_csv(REP / "pricing_scenarios.csv", index=False, float_format="%.6f")


def waiver_benchmark(db):
    """Account for the ITT difference in INR per assignment before shared expenses."""
    arms = (
        db.sql("""
        WITH fees AS (
          SELECT customer_id, sum(fee) AS received
          FROM post_orders WHERE band='Night' GROUP BY customer_id
        )
        SELECT arm, count(*) AS users, avg(night_orders) AS orders_per_user,
               avg(night_cm) AS cm_per_user, avg(coalesce(received,0)) AS fees_per_user,
               sum(night_cm)/sum(night_orders) AS cm_per_order
        FROM mart_experiment_users LEFT JOIN fees USING(customer_id)
        GROUP BY arm
    """)
        .df()
        .set_index("arm")
    )
    paid = arms.loc["control"]
    free = arms.loc["free_delivery"]
    fee_change = free.fees_per_user - paid.fees_per_user
    effect = free.cm_per_user - paid.cm_per_user
    required = paid.cm_per_user / free.cm_per_order
    return pd.DataFrame(
        [
            dict(
                fee_change=fee_change,
                other_variable_change=effect - fee_change,
                net_change=effect,
                free_orders_per_user=free.orders_per_user,
                needed_orders_per_user=required,
                observed_lift_pct=100 * (free.orders_per_user / paid.orders_per_user - 1),
                needed_lift_pct=100 * (required / paid.orders_per_user - 1),
            )
        ]
    )
