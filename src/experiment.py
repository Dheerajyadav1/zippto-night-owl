"""All tests use assignment units. Never treat orders as independent users."""

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest

from .paths import REP
from .profiling import require

SEED = 92826
ARMS = ["control", "free_delivery"]


def compare(x, y, binary=False):
    """Free minus control. Binary outcomes use percent and percentage points."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    a, b = x.mean(), y.mean()
    diff = b - a
    if binary:
        p = proportions_ztest([y.sum(), x.sum()], [len(y), len(x)])[1]
        se = np.sqrt(a * (1 - a) / len(x) + b * (1 - b) / len(y))
        lo, hi = (diff + np.array([-1, 1]) * stats.norm.ppf(0.975) * se) * 100
        a, b, diff = a * 100, b * 100, diff * 100
    else:
        test = stats.ttest_ind(y, x, equal_var=False)
        p = test.pvalue
        lo, hi = test.confidence_interval()
    return dict(
        control=a,
        free_delivery=b,
        difference=diff,
        lift_pct=100 * diff / a if a > 0 else np.nan,
        low=lo,
        high=hi,
        p=p,
        method="proportion z" if binary else "Welch",
    )


def ratio_bootstrap(arms, rng, draws=2500):
    ratios, boot = [], []
    for g in arms:
        num = g.night_gmv.to_numpy(float)
        den = g.night_orders.to_numpy(float)
        ratios.append(num.sum() / den.sum())
        samples = []
        for i in range(0, draws, 50):
            ix = rng.integers(len(g), size=(min(50, draws - i), len(g)))
            samples.extend(num[ix].sum(axis=1) / den[ix].sum(axis=1))
        boot.append(np.array(samples))
    a, b = ratios
    delta = boot[1] - boot[0]
    lo, hi = np.quantile(delta, [0.025, 0.975])
    return dict(
        control=a,
        free_delivery=b,
        difference=b - a,
        lift_pct=100 * (b / a - 1),
        low=lo,
        high=hi,
        p=2 * stats.norm.sf(abs(b - a) / delta.std(ddof=1)),
        method="user bootstrap",
    )


def weekly_effects(db, users):
    agg = db.sql("""SELECT customer_id,wk,count(*) AS orders,sum(variable_cm) AS margin
                    FROM post_orders WHERE band='Night' GROUP BY ALL""").df()
    grid = users[["customer_id", "arm"]].merge(pd.DataFrame({"wk": range(1, 9)}), how="cross")
    grid = grid.merge(agg, how="left", validate="1:1").fillna(0)
    grid["conversion"] = grid.orders > 0
    rows = []

    def add(period, group, changes=False):
        for k in ("orders", "margin", "conversion"):
            x, y = (group.loc[group.arm == a, k] for a in ARMS)
            r = compare(x, y, k == "conversion" and not changes)
            if changes:
                r["lift_pct"] = np.nan
            rows.append(dict(period=str(period), metric=k, **r))

    for week, g in grid.groupby("wk"):
        add(week, g)
    # Average weekly outcomes per user in each half. Preserve within-person covariance.
    halves = []
    for label, mask in [("early", grid.wk <= 4), ("late", grid.wk > 4)]:
        means = (
            grid[mask].groupby(["customer_id", "arm"])[["orders", "margin", "conversion"]].mean()
        )
        means.conversion *= 100
        halves.append(means)
        add(label, means.reset_index(), True)
    add("late minus early", (halves[1] - halves[0]).reset_index(), True)
    return pd.DataFrame(rows)


def experiment(db):
    u = db.sql("SELECT * FROM mart_experiment_users ORDER BY customer_id").df()
    require(u.customer_id.is_unique and u.arm.notna().all(), "Invalid ITT denominator")
    idle = float(db.sql("SELECT sum(idle_cost) FROM fact_store_nights").fetchone()[0])
    u["conversion_pct"] = u.night_orders > 0
    u["repeat_pct"] = u.night_orders >= 2
    u["day_orders"] = u.all_orders - u.night_orders
    u["day_cm"] = u.all_cm - u.night_cm
    u["allocated_night_cm"] = (
        u.night_cm - u.active_fixed - idle / (2 * u.groupby("arm").customer_id.transform("size"))
    )
    u["allocated_all_cm"] = u.allocated_night_cm + u.day_cm
    u = pd.concat([u, pd.get_dummies(u.city, dtype=float)], axis=1)
    arms = [u[u.arm == a] for a in ARMS]
    sizes = [len(g) for g in arms]
    srm = stats.chisquare(sizes)
    city_test = stats.chi2_contingency(pd.crosstab(u.city, u.arm))
    errors = db.sql("""SELECT count(*) FROM post_orders WHERE band='Night' AND
                    ((arm='control' AND fee<>25) OR (arm='free_delivery' AND fee<>0))""").fetchone()[
        0
    ]
    balance = []
    for k in ["pre_orders", "pre_gmv", "tenure", *sorted(u.city.unique())]:
        a, b = [g[k] for g in arms]
        sd = np.sqrt((a.var() + b.var()) / 2)
        balance.append(
            dict(
                feature=k, control=a.mean(), free_delivery=b.mean(), smd=(b.mean() - a.mean()) / sd
            )
        )
    bal = pd.DataFrame(balance)
    effects = []
    for metric in [
        "conversion_pct",
        "night_orders",
        "repeat_pct",
        "night_gmv",
        "night_cm",
        "allocated_night_cm",
        "all_orders",
        "all_gmv",
        "all_cm",
        "allocated_all_cm",
        "day_orders",
        "day_cm",
    ]:
        x, y = [g[metric] for g in arms]
        effects.append(dict(metric=metric, **compare(x, y, metric.endswith("_pct"))))
    effects.append(dict(metric="night_aov", **ratio_bootstrap(arms, np.random.default_rng(SEED))))
    effects = pd.DataFrame(effects)
    effects["n_control"], effects["n_free"] = sizes
    by_week = weekly_effects(db, u)
    checks = dict(
        n_control=sizes[0],
        n_free=sizes[1],
        srm_chi2=srm.statistic,
        srm_p=srm.pvalue,
        city_p=city_test.pvalue,
        crossover_flags=errors,
        zero_orders=(u.all_orders == 0).sum(),
        zero_night=(u.night_orders == 0).sum(),
        max_abs_smd=bal.smd.abs().max(),
    )
    for name, t in [
        ("checks", pd.DataFrame([checks])),
        ("effects", effects),
        ("balance", bal),
        ("weekly", by_week),
    ]:
        t.to_csv(REP / f"experiment_{name}.csv", index=False)
    render(effects, by_week, bal, checks)


def render(e, w, b, c):
    import plotly.express as px

    from .charts import NAVY, TEAL, styled

    plots = []
    for metric, title in [
        ("orders", "Night orders per assignment"),
        ("margin", "Night variable contribution per assignment (INR)"),
        ("conversion", "Night conversion (%)"),
    ]:
        t = w[(w.metric == metric) & w.period.str.isnumeric()]
        fig = styled(
            px.line(
                t,
                x="period",
                y=ARMS,
                markers=True,
                color_discrete_sequence=[NAVY, TEAL],
                labels=dict(period="Launch week", value=title, variable="Group"),
            )
        )
        plots.append(
            fig.to_html(
                full_html=False, include_plotlyjs="cdn" if not plots else False, div_id=metric
            )
        )
    (REP / "experiment_charts.html").write_text(
        '<meta charset="utf-8"><h1>Night outcomes by assignment</h1>' + "".join(plots),
        encoding="utf8",
    )
    mechanism = pd.read_csv(REP / "waiver_benchmark.csv").iloc[0]
    a = e.set_index("metric")
    order, cm, all_cm = [a.loc[k] for k in ("night_orders", "night_cm", "all_cm")]
    weekly = w[w.metric == "orders"].set_index("period")
    change = weekly.loc["late minus early"]
    text = f"""# The waiver buys orders at a cost

The offer raises night frequency by {order.lift_pct:.2f}% but reduces night variable contribution by INR {abs(cm.difference):.2f} per assigned user (95% interval {cm.low:.2f} to {cm.high:.2f}). Across all hours the estimated contribution change is INR {all_cm.difference:.2f} ({all_cm.low:.2f} to {all_cm.high:.2f}). Treat offsetting daytime effects as uncertain. Do not scale the blanket waiver.

## Why the fee waiver falls short
The free arm earned INR {-mechanism.fee_change:.2f} less in fees per assigned user. Goods margin after rider and packaging charges increased by INR {mechanism.other_variable_change:.2f}, leaving a net change of INR {mechanism.net_change:.2f}. At the observed free-order contribution, the offer needs {mechanism.needed_orders_per_user:.3f} night orders per assignment to match control, compared with {mechanism.free_orders_per_user:.3f} observed. That implies {mechanism.needed_lift_pct:.2f}% lift over control. This threshold compares pricing strategies before fixed expenses. It assumes the same contribution on each additional order.

## Integrity and balance
The customer and assignment keys match exactly. No missing or duplicate assignments. Control has {c["n_control"]:,} users, free delivery {c["n_free"]:,}. There are {c["zero_orders"]:,} with no deliveries after launch and {c["zero_night"]:,} with no night delivery. All stay in the denominator. The hypothesized equal split gives chi-square {c["srm_chi2"]:.3f}, p={c["srm_p"]:.4f}. City composition p={c["city_p"]:.4f}. Observed night fee exceptions to INR 25 control / 0 free are {c["crossover_flags"]}. Delivery records cannot verify whether nonbuyers saw the offer.

{b.to_markdown(index=False, floatfmt=".5f")}

SMD divides the arm difference by the root mean of the two sample variances. Tenure measures days from signup to launch. A small imbalance can occur by chance. Check absolute magnitude alongside the assignment test.

## Intention to treat
Each mean covers the full eight weeks per assigned user. Conversion and repeat mean at least one and at least two night orders, in percent of all assignments. Differences use free minus control. Percentage differences are in points. Lift uses positive control means only. AOV is total night GMV over night deliveries and can reflect changes in buyer mix. All financial figures are INR.

{e.drop(columns=["n_control", "n_free"]).to_markdown(index=False, floatfmt=".6g", missingval="n/a")}

Two-sided 95% intervals cover absolute differences. Conversion and repeat use pooled two-proportion z tests with unpooled Wald intervals. User means use Welch tests. AOV uses 2,500 independent within-arm user resamples including zeros, percentile intervals and a normal test with bootstrap standard error (seed {SEED}). Absolute changes are the business effect sizes. Frequency and variable night contribution are the main decision measures. Other tests are exploratory, without multiplicity adjustment. These priorities were selected retrospectively.

Shared active costs follow order shares. Idle cost is halved across arms then divided by assignments. Allocated outcomes are accounting comparisons conditional on that split. Their nominal intervals ignore allocation dependence. Variable contribution measures incremental pricing economics at unchanged capacity. A fee experiment cannot identify the effect of opening stores or lifetime value. City congestion and spillovers may link users.

## Novelty
Volume lift moves from {weekly.loc["1", "lift_pct"]:.1f}% in week one to {weekly.loc["8", "lift_pct"]:.2f}% in week eight. The change in the weekly treatment gap is {change.difference:.4f} orders per user (95% interval {change.low:.4f} to {change.high:.4f}). This is consistent with fading novelty. Seasonality or changing participation could also affect the pattern.

{w.to_markdown(index=False, floatfmt=".5g")}

Early and late average four weekly outcomes per person, including zero weeks. The final contrast compares each person's late-minus-early change across arms. Conversion uses weekly percent. Relative lift is omitted on these contrasts. See [weekly charts](experiment_charts.html).
"""
    (REP / "experiment_analysis.md").write_text(text.replace(" nan ", " n/a "), encoding="utf8")
