"""One additive ledger powers report totals and arbitrary dashboard slices."""

import numpy as np
import pandas as pd

from .paths import PUB, REP, SCALE

AMOUNTS = [
    "gmv",
    "refund",
    "discount",
    "fee",
    "revenue",
    "rider",
    "packaging",
    "variable_cm",
    "fixed_cost",
]
ADDITIVE = ["orders", "on_time_orders", "within_ten", "minutes_sum", "nights", *AMOUNTS]


def ledger(db):
    # Aggregate first, keep monetary values in 1/10000 INR for exact summation.
    sums = ", ".join(f"(sum({k})*{SCALE})::BIGINT AS {k}" for k in AMOUNTS)
    data = db.sql(f"""
        SELECT city,store_id,wk,hr,band,arm,count(*) AS orders,
               sum(on_time)::BIGINT AS on_time_orders,
               sum(elapsed_minutes<=10)::BIGINT AS within_ten,
               sum(elapsed_minutes)::BIGINT AS minutes_sum, {sums}
        FROM post_orders GROUP BY ALL ORDER BY city,store_id,wk,hr,arm
    """).df()
    data["nights"] = 0.0
    # Fully idle nights have no buyer or hour. Split equally over four hours
    # and two arms. No allocation is recalculated after applying filters.
    idle = db.sql("SELECT * FROM fact_store_nights WHERE orders=0").df()
    if len(idle):
        parts = []
        for s in idle.itertuples():
            for hr in range(4):
                for arm in ["control", "free_delivery"]:
                    parts.append(
                        {
                            **dict.fromkeys(ADDITIVE, 0),
                            "city": s.city,
                            "store_id": s.store_id,
                            "wk": s.wk,
                            "hr": hr,
                            "arm": arm,
                            "band": "Night",
                            "fixed_cost": int(s.idle_cost * SCALE) // 8,
                        }
                    )
        data = pd.concat([data, pd.DataFrame(parts)], ignore_index=True)
    price = db.sql("SELECT nightly FROM parameters").fetchone()[0]
    data["nights"] = data.fixed_cost / int(price * SCALE)
    expected = db.sql("SELECT sum(nightly) FROM fact_store_nights").fetchone()[0]
    if data.fixed_cost.sum() != int(expected * SCALE):
        raise ValueError("Store allocation failed to reconcile to the complete calendar")
    if not (data.revenue - data.packaging - data.rider == data.variable_cm).all():
        raise ValueError("Contribution does not reconcile with revenue and expenses")
    # Retain hour granularity locally. Export only band totals for each selectable slice.
    grouped = data.groupby(["city", "store_id", "wk", "band", "arm"], as_index=False)[
        ADDITIVE
    ].sum()
    grouped.to_parquet(PUB / "ledger.parquet", index=False, compression="zstd")
    return data


def summary(data, by=()):
    if by:
        z = data.groupby(list(by), as_index=False, observed=True)[ADDITIVE].sum()
    else:
        z = pd.DataFrame([{k: data[k].sum() for k in ADDITIVE}])
    z[AMOUNTS] = z[AMOUNTS] / SCALE
    n = z.orders.replace(0, np.nan)
    z["net_gmv"] = z.gmv - z.refund
    z["cm"] = z.variable_cm - z.fixed_cost
    z["cm_order"] = z.cm / n
    z["aov"] = z.gmv / n
    z["on_time_pct"] = 100 * z.on_time_orders / n
    z["ten_min_pct"] = 100 * z.within_ten / n
    z["mean_minutes"] = z.minutes_sum / n
    z["refund_pct"] = 100 * z.refund / z.gmv.replace(0, np.nan)
    z["variable_order"] = z.variable_cm / n
    # An operating threshold needs a complete night bill. Never use all-hours
    # volume, a partial hour or a single arm as store-night demand.
    complete = "hr" not in by and "arm" not in by and data.arm.nunique() == 2
    night_only = z.band.eq("Night") if "band" in by else data.band.eq("Night").all()
    exposed = (z.fixed_cost > 0) & night_only & complete
    positive = z.variable_order.where(exposed & (z.variable_order > 0))
    z["break_even_orders"] = np.ceil(z.fixed_cost.where(z.fixed_cost > 0) / positive)
    z["orders_per_night"] = z.orders.where(exposed) / z.nights.replace(0, np.nan)
    z["break_even_per_night"] = z.fixed_cost / z.nights.replace(0, np.nan) / positive
    return z


def scenario(row, demand=0, cost=0):
    return row.variable_cm * (1 + demand / 100) - row.fixed_cost * (1 + cost / 100)


def sensitivity(row):
    return pd.DataFrame(
        [
            dict(demand_change_pct=d, fixed_change_pct=c, cm=scenario(row, d, c))
            for d in (-20, 0, 20, 40, 60)
            for c in (-20, -10, 0, 10, 20)
        ]
    )


def economics(db, policy):
    from .charts import save_charts

    df = ledger(db)
    save_charts(df, REP / "economics_charts.html")
    night = df[df.band == "Night"]
    for name, sub, by in [
        ("bands", df, ["band"]),
        ("cities", night, ["city"]),
        ("stores", night, ["city", "store_id"]),
        ("hours", df, ["band", "hr"]),
        ("city_hours", df, ["city", "hr"]),
        ("weekly", df, ["wk", "band"]),
        ("all", df, []),
    ]:
        t = summary(sub, by)
        t["cm_if_returns_reverse_goods_margin"] = t.cm - policy["gross_margin_on_goods"] * t.refund
        if "cm_order" in t:
            t = t.sort_values("cm_order")
        # Export exact financial totals to their four-place precision. Ratios retain more digits.
        for key in AMOUNTS + ["cm", "net_gmv", "cm_if_returns_reverse_goods_margin"]:
            t[key] = t[key].map("{:.4f}".format)
        t.to_csv(REP / f"economics_{name}.csv", index=False, float_format="%.10f")
    night_totals = summary(night).iloc[0]
    sensitivity(night_totals).to_csv(REP / "sensitivity.csv", index=False)
    counts = db.sql(
        "SELECT count(*),count(*) FILTER(WHERE orders=0),sum(nightly) FROM fact_store_nights"
    ).fetchone()
    cities = summary(night, ["city"]).sort_values("cm_order")
    stores = summary(night, ["city", "store_id"]).sort_values("cm_order")

    def table(t):
        return t[
            [
                *([k for k in ["city", "store_id"] if k in t]),
                "orders",
                "variable_cm",
                "fixed_cost",
                "cm",
                "cm_order",
                "orders_per_night",
                "break_even_per_night",
            ]
        ].to_markdown(index=False, floatfmt=".2f")

    alt = (
        night_totals.cm - policy["gross_margin_on_goods"] * night_totals.refund
    ) / night_totals.orders
    body = f"""# Operating contribution | INR | 28 Sep to 22 Nov 2026

## Observed
{summary(df, ["band"]).set_index("band").T.to_markdown(floatfmt=".4f").replace("nan", "n/a")}

The cost sheet defines revenue as 0.22 x (GMV less recorded discount) plus the fee collected. A promo label adds no extra charge. Rider rates use the original local hour. Packaging applies once per delivery. Net GMV and refund rates use original-order attribution. The sheet gives no rule for returned inventory, fees, recoveries or promo funding. Applying its literal formula to delivered baskets yields INR {night_totals.cm_order:.2f} at night. If each refunded rupee instead reverses 22 paise of goods margin, this falls to INR {alt:.2f}. Neither scenario includes overhead or unspecified costs.

All {counts[0]} enabled store-nights cost INR {counts[2]:,.2f}, including {counts[1]} idle. Active costs follow orders on that store-date with the final fractional units distributed by order ID. Empty nights remain in the original store, city and week, split equally across four hours and two arms. Hour and arm shares are allocations, not savings from closing an hour or withdrawing a waiver. Effective nights in filtered views equal fixed cost divided by the nightly tariff.

## City economics
{table(cities)}

## Stores ranked by contribution per order, lowest first
{table(stores)}

## Scenarios, not predictions
At constant basket, fee mix and unit variable cost, contribution turns nonnegative at {night_totals.break_even_orders:,.0f} orders across this calendar, or {night_totals.break_even_per_night:.2f} per store-night on average. A nonpositive variable margin has no finite positive break-even with fixed costs. Avoid interpreting allocated subgroup thresholds as operating commitments. The grid shows INR contribution. Rows change demand, columns change fixed cost, both in percent.

{sensitivity(night_totals).pivot(index="demand_change_pct", columns="fixed_change_pct", values="cm").to_markdown(floatfmt=".2f")}
"""
    (REP / "unit_economics.md").write_text(body, encoding="utf8")
    print("Calendar reconciliation:", counts)
    return df
