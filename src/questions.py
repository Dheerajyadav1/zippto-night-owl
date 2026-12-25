"""Read only. Match approved questions without executing user text."""
import json
import re
import pandas as pd
from .paths import REP

EXAMPLES = ["Which city has the lowest night contribution margin?",
            "Is free delivery profitable?", "Which hour receives the most night orders?",
            "What is the night customer repeat rate?"]


def ask(question):
    q = " ".join(re.findall("[a-z0-9]+",question.lower()))
    approved = [
        r"(which|what) city (has|had) the (lowest|worst|most negative) night (contribution )?margin( per order)?",
        r"(is|was) free delivery profitable",
        r"(which|what) hour (receives|has|had) the most night orders",
        r"(what is )?(the )?night (customer )?repeat rate"]
    matches = [i for i,pattern in enumerate(approved) if re.fullmatch(pattern,q)]
    if not matches:
        return "I can answer only the four listed business questions. Try one of the examples.",None
    i = matches[0]
    answers = json.loads((REP/"business_answers.json").read_text())
    if i==0:
        r = answers[6]["answer"][0]
        return f"{r['city']} had the lowest night margin at ₹{r['cm_per_order']:.2f} per delivery.",answers[6]["sql"]
    if i==1:
        r = pd.read_csv(REP/"experiment_effects.csv").set_index("metric").loc["night_cm"]
        return (f"The waiver reduced night contribution by ₹{-r.difference:.2f} per assigned user "
                f"(95% interval ₹{r.low:.2f} to ₹{r.high:.2f}).","Mean night variable contribution per assignment, free minus control.")
    if i==2:
        h = pd.read_csv(REP/"economics_hours.csv").query("band=='Night'").nlargest(1,"orders").iloc[0]
        return f"The hour starting {h.hr:02d}:00 IST led with {h.orders:,} deliveries.","Night deliveries grouped by local purchase hour, descending count."
    return f"{answers[7]['answer'][0]['repeat_pct']:.2f}% of night buyers ordered at night at least twice.",answers[7]["sql"]
