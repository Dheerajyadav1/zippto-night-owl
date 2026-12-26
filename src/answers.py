"""Generate the answer table only after an independent Pandas replication."""

import json
import re

import numpy as np
import pandas as pd

from .paths import END, LAUNCH, RAW, REP, SQL
from .questions import answer_text


def replicate(frames, policy):
    raw = frames["orders"]
    u = raw.drop_duplicates("order_id", keep="last").query("not is_test").copy()
    o = u.query("status == 'DELIVERED'").copy()
    # Alternate clock path: explicitly attach +05:30 to app rows, parse together.
    iso = o.created_at.where(o.source_system.eq("legacy_pos"), o.created_at + "+05:30")
    local = pd.to_datetime(iso, format="mixed", utc=True).dt.tz_convert("Asia/Kolkata")
    o["hr"] = local.dt.hour
    o["market"] = o.store_id.map(frames["stores"].set_index("store_id").city)
    post = o.loc[local >= pd.Timestamp(LAUNCH, tz="Asia/Kolkata")].copy()
    amounts = -u[u.gmv < 0].set_index("order_id").gmv
    post["returns"] = (post.order_id + "-R").map(amounts).fillna(0)
    post["net"] = post.gmv - post.returns
    rate = frames["cost_rider_by_hour"].set_index("hour").rider_cost_per_order
    post["cm"] = (
        (post.gmv - post.discount) * policy["gross_margin_on_goods"]
        + post.delivery_fee
        - post.hr.map(rate)
        - policy["packaging_cost_per_order"]
    )
    costs = (
        frames["stores"].groupby("city").night_enabled.sum()
        * len(pd.date_range(LAUNCH, END))
        * policy["night_store_cost_per_store_per_night_inr"]
    )
    net = post.groupby("market").net.sum().sort_values(ascending=False)
    n = post[post.hr <= 3]
    pair = [("Day", post[post.hr > 3]), ("Night", n)]
    city = n.groupby("market").cm.agg(["sum", "size"])
    unit = (city["sum"] - costs) / city["size"]
    counts = n.customer_id.value_counts()
    users = frames["experiment_assignment"].copy()
    users["n"] = users.customer_id.map(counts).fillna(0)
    a = users.groupby("experiment_group").n.mean()
    return [
        [(len(o),)],
        [(key, value, i + 1) for i, (key, value) in enumerate(net.items())],
        [(100 * len(n) / len(post),)],
        [(k, g.gmv.sum() / len(g)) for k, g in pair],
        [(k, 100 * (g.delivered_minutes <= g.promised_minutes).sum() / len(g)) for k, g in pair],
        [(k, (g.cm.sum() - (costs.sum() if k == "Night" else 0)) / len(g)) for k, g in pair],
        [(unit.idxmin(), unit.min())],
        [(100 * (counts > 1).mean(),)],
        [(k, 100 * g.returns.sum() / g.gmv.sum()) for k, g in pair],
        [(raw.order_id.duplicated().sum(),)],
        [(raw.source_system.eq("legacy_pos").sum(),)],
        [(a.free_delivery, a.control, 100 * (a.free_delivery - a.control) / a.control)],
    ]


NOTES = [
    (
        "Count final deliveries.",
        "Sets the activity base for pre/post comparisons.",
        "Last copy per ID then remove tests and non-deliveries",
    ),
    (
        "Rank sum of gross basket less linked returns by store city.",
        "Bengaluru leads net merchandise value.",
        "Store mapping, match negative rows by suffix and sort net sums",
    ),
    (
        "Divide night deliveries by all deliveries.",
        "About one in six orders is placed at night.",
        "Count IST hours 0 through 3 after explicit timezone parsing",
    ),
    (
        "Mean gross basket within each band.",
        "Smaller night baskets earn less goods margin.",
        "Total basket divided by delivery count",
    ),
    (
        "Share with elapsed minutes at or below each promise.",
        "Night meets its 15-minute promise more often than day meets its 10-minute promise.",
        "Count rowwise comparisons in each band",
    ),
    (
        "Sum contribution before stores, subtract full calendar expense at night, divide by orders.",
        "Night loses money despite positive variable contribution.",
        "Reprice by IST hour, use eligible store count times 56 dates",
    ),
    (
        "Rank night contribution after city fixed cost per delivery.",
        "Hyderabad has the largest loss per delivery.",
        "Subtract enabled stores times dates and find minimum",
    ),
    (
        "Share of unique night buyers with at least two such orders.",
        "Repeat is high among adopters. This conditions on buying.",
        "Frequency counts above one divided by active night customers",
    ),
    (
        "Divide linked refund amount by gross basket total in each band.",
        "A higher share of night basket value is returned.",
        "Sum negative amounts attached by parent ID",
    ),
    (
        "All raw events less unique event IDs, including refund copies.",
        "ID normalization prevents overstating demand.",
        "Count repeated IDs in CSV order",
    ),
    (
        "Count Z suffixes in untouched input.",
        "A clock error can shift both launch and cost hour.",
        "Count legacy source rows after proving equivalence",
    ),
    (
        "Average counts across all assigned users. Lift uses control as base.",
        "The waiver increases order volume. See the user-level margin test.",
        "Map purchase counts onto assignments and replace missing with zero",
    ),
]


def answers(db, frames, policy):
    text = (RAW / "questions.md").read_text(encoding="utf8").replace("**", "")
    questions = re.findall(r"^\d+\. (.*)$", text, re.M)
    results = []
    document = [
        "# Business answers | INR and IST",
        "Independent Python checks use the last copy and an alternate timezone parser.",
    ]
    for i, (file, q, target, notes) in enumerate(
        zip(sorted(SQL.glob("q*.sql")), questions, replicate(frames, policy), NOTES, strict=True), 1
    ):
        query = file.read_text().strip()
        df = db.sql(query).df()
        for row, want in zip(df.itertuples(index=False, name=None), target, strict=True):
            for x, y in zip(row, want, strict=True):
                if isinstance(x, str):
                    if x != y:
                        raise ValueError(file)
                else:
                    np.testing.assert_allclose(x, y, atol=1e-7, rtol=1e-12, err_msg=str(file))
        scope = (
            "All raw rows" if i in (10, 11) else ("All weeks" if i == 1 else "Since launch, IST")
        )
        if i == 12:
            scope += ", all assignments"
        calc, meaning, check = notes
        rows = df.to_dict("records")
        result = dict(
            id=f"Q{i}",
            question=q,
            answer=rows,
            filters=scope,
            calculation=calc,
            interpretation=meaning,
            validation="PASS | " + check,
            sql=query,
        )
        results.append(result)
        view = df.copy()
        for key, series in df.items():
            if pd.api.types.is_integer_dtype(series):
                view[key] = series.map("{:,}".format)
            elif pd.api.types.is_float_dtype(series):
                fmt = "{:,.6f}" if key in ("control", "free_delivery") else "{:,.2f}"
                view[key] = series.map(fmt.format)
        document.append(
            f"## Q{i}. {q}\n\n{view.to_markdown(index=False, disable_numparse=True)}\n\n{scope}. {calc} {meaning}\n\nPython check passed. {check}.\n\n```sql\n{query}\n```"
        )
    (REP / "business_answers.md").write_text("\n\n".join(document) + "\n", encoding="utf8")
    (REP / "business_answers.json").write_text(json.dumps(results, indent=2) + "\n")
    flat = pd.DataFrame([{**r, "answer": answer_text(r)} for r in results])
    path = REP / "business_answers.csv"
    flat.to_csv(path, index=False, encoding="utf-8-sig")
    alias = REP / "Business_Answers.csv"
    if not alias.exists() or not alias.samefile(path):
        alias.write_bytes(path.read_bytes())
    print("12 SQL results match independent replication.")
