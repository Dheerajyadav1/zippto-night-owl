"""Eight weeks of demand. Validate forecasts at the decision horizon."""

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from .paths import END, LAUNCH, REP


def daytime(db):
    users = db.sql("""SELECT night_orders>0 AS adopter, pre_orders,pre_gmv,
             all_orders-night_orders AS post_orders, all_gmv-night_gmv AS post_gmv
             FROM mart_experiment_users""").df()
    out = users.groupby("adopter").mean()
    out.insert(0, "users", users.groupby("adopter").size())
    out["change_orders"] = out.post_orders - out.pre_orders
    out["change_gmv"] = out.post_gmv - out.pre_gmv
    out.to_csv(REP / "daytime.csv")
    shift = out.loc[True, "change_orders"] - out.loc[False, "change_orders"]
    effect = pd.read_csv(REP / "experiment_effects.csv").set_index("metric").loc["day_orders"]
    text = f"""# Daytime shopping | eight weeks on each side

Adopter means at least one night delivery after launch. All assigned users are included. Values except users are per person. No pre-launch deliveries fell before 04:00 IST.

{out.to_markdown(floatfmt=".4f")}

Adopters started with more day orders but ended close to non-adopters. Their relative change was {shift:+.4f} orders per person. The small decline could reflect displacement or different underlying trends. Adoption is defined by future behavior and selection can explain this pattern. There is no randomized no-access group.

The randomized fee offer changed daytime frequency by {effect.difference:+.4f} per assignment (95% interval {effect.low:.4f} to {effect.high:.4f}). This does not establish daytime cannibalization or rule out a small effect. Test store access separately and follow cohorts longer.
"""
    (REP / "daytime.md").write_text(text, encoding="utf8")


def predict(train, horizon, model):
    if model == "Seasonal naive":
        return np.resize(train[-7:], horizon)
    fit = ExponentialSmoothing(
        train, seasonal_periods=7, seasonal="add", initialization_method="estimated"
    ).fit(optimized=True)
    return np.maximum(fit.forecast(horizon), 0)


def forecast(db):
    s = (
        db.sql("""SELECT day,count(*) AS orders FROM post_orders
                 WHERE band='Night' GROUP BY day ORDER BY day""")
        .df()
        .set_index("day")
        .orders
    )
    s = s.reindex(pd.date_range(LAUNCH, END), fill_value=0)
    y = s.to_numpy(dtype=float)
    trials = []
    for model in ["Seasonal naive", "Additive smoothing"]:
        for cut in range(14, len(y), 7):
            steps = min(28, len(y) - cut)
            preds = predict(y[:cut], steps, model)
            for h, v in enumerate(preds, 1):
                trials.append(
                    dict(
                        model=model,
                        origin=s.index[cut - 1],
                        date=s.index[cut + h - 1],
                        horizon=h,
                        actual=y[cut + h - 1],
                        prediction=v,
                        complete=steps == 28,
                    )
                )
    bt = pd.DataFrame(trials)
    bt["error"] = bt.actual - bt.prediction
    bt.to_csv(REP / "backtest.csv", index=False)
    scores = []
    for horizon, g in [(28, bt[bt.complete]), (7, bt[bt.horizon <= 7])]:
        for model, t in g.groupby("model"):
            scores.append(
                dict(
                    model=model,
                    horizon=horizon,
                    origins=t.origin.nunique(),
                    mae=t.error.abs().mean(),
                    wape_pct=100 * t.error.abs().sum() / t.actual.sum(),
                )
            )
    scores = pd.DataFrame(scores).sort_values(["horizon", "wape_pct"], ascending=[False, True])
    scores.to_csv(REP / "forecast_scores.csv", index=False)
    winner = scores.iloc[0].model
    future = pd.date_range(s.index[-1] + pd.Timedelta(days=1), periods=28)
    future_daily = pd.DataFrame({"date": future, "orders": predict(y, 28, winner)})
    future_daily.to_csv(REP / "forecast_daily.csv", index=False)
    actual = s.rename_axis("date").reset_index()
    val = bt[(bt.model == winner) & (bt.horizon <= 7)]
    actual.merge(val[["date", "prediction"]], how="left", validate="1:1").to_csv(
        REP / "night_history.csv", index=False
    )
    weekly = future_daily.set_index("date").resample("W-MON", closed="left", label="left").sum()
    # Typical magnitude of weekly misses across full 28-day folds.
    eligible = bt[(bt.model == winner) & bt.complete].copy()
    blocks = eligible.groupby(["origin", (eligible.horizon - 1) // 7]).error.sum()
    radius = np.quantile(abs(blocks), 0.90, method="higher")
    weekly["low"] = (weekly.orders - radius).clip(lower=0)
    weekly["high"] = weekly.orders + radius
    weekly.to_csv(REP / "forecast_weekly.csv")
    text = f"""# Unchanged-policy demand scenario

Model selected by smallest pooled 28-day WAPE on three expanding Monday-start holdouts, using daily deliveries. A 7-day check uses six origins. Seasonal naive repeats the last seven days. Estimated additive seasonal smoothing uses a seven-day cycle without trend. Every fit sees only prior dates. MAE measures orders per day. WAPE divides absolute misses by actual volume.

{scores.to_markdown(index=False, floatfmt=".3f")}

**{winner}** refitted on all 56 days yields {weekly.orders.sum():,.0f} orders over the next four weeks. Monday labels mark week starts.

{weekly.to_markdown(floatfmt=".1f")}

Low and high are a planning range using the empirical 90th percentile of absolute weekly errors within complete folds (+/- {radius:.0f}). Folds overlap and the same folds inform model selection. This range has no guaranteed coverage. Eight weeks cannot measure holiday effects, pricing changes, closures or durable growth. Reforecast after any operational change. See backtest.csv for every origin and the dashboard for the actual vs one-week-ahead trace.
"""
    (REP / "forecast.md").write_text(text, encoding="utf8")
    print(text)


def extensions(db):
    daytime(db)
    forecast(db)
