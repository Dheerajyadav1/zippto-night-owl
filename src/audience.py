"""Publish exact pre-aggregated distinct counts. No IDs or hashes in the app."""

from itertools import product

import pandas as pd

from .paths import PUB


def audience(db):
    tables = []
    hours = []
    for location, week, arm, band in product(
        [[], ["city"], ["city", "store_id"]], [[], ["wk"]], [[], ["arm"]], [[], ["band"]]
    ):
        dims = location + week + arm + band
        keys = "".join(k + ", " for k in dims)
        result = db.sql(f"""
           WITH people AS (
             SELECT {keys} customer_id, min(wk) AS first_week, count(*) AS purchases,
                    list(distinct wk) AS weeks
             FROM post_orders GROUP BY ALL
           )
           SELECT {keys} first_week, count(*) AS buyers, sum(purchases>=2)::INTEGER AS repeaters,
                  sum(list_contains(weeks,first_week+1))::INTEGER AS next_week
           FROM people GROUP BY ALL
        """).df()
        # Only show hourly CM for cohorts with at least five orders.
        # Keep sums private and publish just a rounded plotting value.
        hourly = db.sql(f"""
           SELECT {keys} hr, round(avg(variable_cm-fixed_cost),2) AS cm_order
           FROM post_orders GROUP BY ALL HAVING count(*)>=5
        """).df()
        for key in ["city", "store_id", "wk", "arm", "band"]:
            if key not in dims:
                result[key] = 0 if key == "wk" else "All"
                hourly[key] = result[key].iloc[0]
        hours.append(hourly)
        tables.append(result)
    chart = pd.concat(hours, ignore_index=True).sort_values(
        ["city", "store_id", "wk", "arm", "band", "hr"]
    )
    chart.to_parquet(PUB / "hourly.parquet", index=False, compression="zstd")
    df = pd.concat(tables, ignore_index=True).sort_values(
        ["city", "store_id", "wk", "arm", "band", "first_week"]
    )
    df.to_parquet(PUB / "audience.parquet", index=False, compression="zstd")


def select(df, filters):
    for key, value in filters.items():
        if value not in ("All", 0):
            df = df.loc[df[key] == value]
    return df


def cohorts(cube, filters):
    z = cube
    for key, value in filters.items():
        z = z[z[key] == value]
    return z[["first_week", "buyers", "repeaters", "next_week"]].sort_values("first_week")
