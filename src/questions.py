"""Read only. Match approved questions without executing user text."""

import json
import re

import pandas as pd

from .paths import REP

EXAMPLES = [
    "Which city has the lowest night contribution margin?",
    "Is free delivery profitable?",
    "Which hour receives the most night orders?",
    "What is the night customer repeat rate?",
]


def answer_text(result):
    """Readable answer for the CSV, dashboard and guided Q&A. JSON retains precision."""
    rows = result["answer"]
    first = rows[0]
    key = result["id"]
    if key == "Q1":
        return f"{first['delivered']:,} delivered orders"
    if key == "Q2":
        return " · ".join(f"{r['position']}. {r['city']} ₹{r['net_gmv']:,.2f}" for r in rows)
    if key == "Q3":
        return f"{first['night_pct']:.2f}% of post-launch deliveries"
    fields = {"Q4": "aov", "Q5": "on_time_pct", "Q6": "cm_per_order", "Q9": "refund_pct"}
    if key in fields:
        unit = fields[key]

        def value(x):
            if unit.endswith("_pct"):
                return f"{x:.2f}%"
            return ("−" if x < 0 else "") + f"₹{abs(x):,.2f}"

        return " · ".join(f"{row['band']} {value(row[unit])}" for row in rows)
    if key == "Q7":
        return (
            f"{first['city']} recorded a loss of ₹{-first['cm_per_order']:.2f} per night delivery"
        )
    if key == "Q8":
        return f"{first['repeat_pct']:.2f}% of active night buyers placed at least two night orders"
    if key == "Q10":
        return f"{first['removed']:,} duplicate event rows removed"
    if key == "Q11":
        return f"{first['utc_rows']:,} raw UTC timestamps"
    if key == "Q12":
        return (
            f"Free {first['free_delivery']:.6f} · Control {first['control']:.6f} "
            f"night orders per assignment · Lift {first['lift_pct']:+.2f}%"
        )
    raise ValueError("Unrecognized question ID")


def normalize(text):
    return " ".join(re.findall("[a-z0-9]+", text.lower()))


def ask(question):
    q = normalize(question)
    answers = json.loads((REP / "business_answers.json").read_text(encoding="utf8"))
    for item in answers:
        if q in {item["id"].lower(), normalize(item["question"])}:
            return answer_text(item) + ". " + item["interpretation"], item["sql"]
    approved = [
        r"(which|what) city (has|had) the (lowest|worst|most negative) night (contribution )?margin( per order)?",
        r"(is|was) free delivery profitable",
        r"(which|what) hour (receives|has|had) the most night orders",
        r"(what is )?(the )?night (customer )?repeat rate",
    ]
    matches = [i for i, pattern in enumerate(approved) if re.fullmatch(pattern, q)]
    if not matches:
        return (
            "Try a listed question, the exact assignment wording or a question ID from Q1 to Q12.",
            None,
        )
    i = matches[0]
    if i == 0:
        return answer_text(answers[6]), answers[6]["sql"]
    if i == 1:
        r = pd.read_csv(REP / "experiment_effects.csv").set_index("metric").loc["night_cm"]
        return (
            f"The waiver reduced night contribution before store costs by ₹{-r.difference:.2f} per assigned user "
            f"(95% interval −₹{-r.low:.2f} to −₹{-r.high:.2f}).",
            "Mean night variable contribution per assignment, free minus control.",
        )
    if i == 2:
        h = (
            pd.read_csv(REP / "economics_hours.csv")
            .query("band=='Night'")
            .nlargest(1, "orders")
            .iloc[0]
        )
        return (
            f"The hour starting {h.hr:02d}:00 IST led with {h.orders:,} deliveries.",
            "Night deliveries grouped by local purchase hour, descending count.",
        )
    return (
        f"{answers[7]['answer'][0]['repeat_pct']:.2f}% of night buyers ordered at night at least twice.",
        answers[7]["sql"],
    )
