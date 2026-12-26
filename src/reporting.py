"""Compact vector report. Coordinates are measured downwards from page top."""

import json

import pandas as pd
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen.canvas import Canvas

from .paths import REP

W, H = A4
L, R = 42, W - 42
SPAN = R - L
NAVY, INK, GREEN, RED, GRAY, PALE = "#102542", "#243B55", "#007669", "#AE3442", "#526880", "#EFF4F7"


class Book:
    def __init__(self, filename):
        self.c = Canvas(str(REP / filename), pagesize=A4, invariant=True)
        self.c.setTitle("Zippto Night Owl | " + filename.split(".")[0].replace("_", " "))
        self.c.setAuthor("Night Owl Analytics")
        self.page = 0

    def box(self, x, y, w, h, color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, H - y - h, w, h, stroke=0, fill=1)

    def label(self, x, y, value, size=10, color=INK, bold=False, align=False, font=None):
        face = font or ("Helvetica-Bold" if bold else "Helvetica")
        width = self.c.stringWidth(str(value), face, size)
        start = x - width if align else x
        if start < 0 or start + width > W or y > H - 10:
            raise ValueError(f"Out of bounds on {self.page}: {value}")
        self.c.setFont(face, size)
        self.c.setFillColor(HexColor(color))
        self.c.drawString(start, H - y, str(value))

    def start(self, section, title, sub):
        if self.page:
            self.c.showPage()
        self.page += 1
        self.box(0, 0, W, 6, GREEN)
        self.label(L, 39, "ZIPPTO" + "   /   NIGHT OWL", 10, GREEN, True)
        self.label(R, 39, section.upper(), 9, GRAY, True, True)
        size = min(24, SPAN / self.c.stringWidth(title, "Helvetica-Bold", 1))
        self.label(L, 82, title, size, NAVY, True)
        self.label(L, 105, sub, 10, GRAY)
        self.box(L, 794, SPAN, 1, "#DAE4EB")
        self.label(
            L,
            813,
            "ZIPPTO"
            + "     /     FINANCE & GROWTH                                      V1.1     /     INR     /     IST",
            8,
            GRAY,
            True,
        )
        self.label(R, 813, f"{self.page:02}", 9, GREEN, True, True)

    def paragraph(self, y, s, size=10.5, width=SPAN, x=L, color=INK):
        for line in simpleSplit(s, "Helvetica", size, width):
            self.label(x, y, line, size, color)
            y += size * 1.42
        return y

    def heading(self, y, s):
        self.label(L, y, s, 13, NAVY, True)

    def tiles(self, y, items):
        width = (SPAN + 8) / len(items)
        for i, (tag, value, color) in enumerate(items):
            left = L + i * width
            self.box(left, y, width - 8, 69, PALE)
            self.label(left + 11, y + 21, tag.upper(), 8, GRAY, True)
            self.label(left + 11, y + 49, value, 17, color, True)

    def table(self, y, headers, rows, widths=None, h=24, size=9.5):
        widths = widths or [1] * len(headers)
        for i, row in enumerate([headers, *rows]):
            self.box(L, y, SPAN, h, NAVY if i == 0 else (PALE if i % 2 else "#FFFFFF"))
            x = L
            for j, (v, w) in enumerate(zip(row, widths, strict=True)):
                width = SPAN * w / sum(widths)
                face = "Helvetica-Bold" if not i or not j else "Helvetica"
                fs = min(size, (width - 12) / max(0.01, self.c.stringWidth(str(v), face, 1)))
                if fs < 7.3:
                    raise ValueError((self.page, v, fs))
                color = "#FFFFFF" if not i else (RED if str(v).startswith("-") else INK)
                self.label(
                    x + 7 if not j else x + width - 7,
                    y + h * 0.65,
                    v,
                    fs,
                    color,
                    not i or not j,
                    j > 0,
                )
                x += width
            y += h
        return y

    def bars(self, y, labels, values):
        for i, (key, val) in enumerate(zip(labels, values)):
            t = y + i * 28
            self.label(L, t + 11, key, 10, NAVY, True)
            self.box(L + 100, t, 320, 13, PALE)
            self.box(
                L + 100,
                t,
                320 * abs(val) / max(abs(v) for v in values),
                13,
                RED if val < 0 else GREEN,
            )
            self.label(R, t + 11, f"{val:,.2f}", 10, RED if val < 0 else GREEN, True, True)

    def trend(self, y, series, labels, units):
        lo, hi = min(min(a) for a in series), max(max(a) for a in series)
        pad = (hi - lo) * 0.15 or 1
        lo, hi = lo - pad, hi + pad
        for i in range(4):
            self.box(L + 45, y + 40 * i, SPAN - 45, 0.6, "#D6E1E9")
            self.label(
                L + 38, y + 40 * i + 3, f"{hi - (hi - lo) * i / 3:,.2f}", 8, GRAY, False, True
            )
        for color, arr in zip([GREEN, NAVY, RED], series):
            path = self.c.beginPath()
            for i, v in enumerate(arr):
                x = L + 45 + (SPAN - 45) * i / (len(arr) - 1)
                t = y + (hi - v) / (hi - lo) * 120
                if i == 0:
                    path.moveTo(x, H - t)
                    self.label(x - 8, y - 12, units, 8, GRAY)
                else:
                    path.lineTo(x, H - t)
                self.c.setFillColor(HexColor(color))
                self.c.circle(x, H - t, 2.8, stroke=0, fill=1)
                self.label(x - 8, y + 136, labels[i], 8, GRAY)
            self.c.setLineWidth(1.8)
            self.c.setStrokeColor(HexColor(color))
            self.c.drawPath(path, fill=0, stroke=1)

    def save(self):
        self.c.save()


def read(name):
    return pd.read_csv(REP / f"{name}.csv")


def cash(x):
    return f"{x:,.2f}"


def benchmark_page(b):
    t = read("operating_benchmarks")
    s = read("pricing_scenarios")
    paid = s[s.arm == "control"].set_index("city").loc[t.city]
    free = s[s.arm == "free_delivery"].set_index("city")
    b.start(
        "09    /    Operating benchmarks",
        "Which city merits a paid pilot?",
        "Eight-week comparison    /    Observed store economics and alternative pricing policies",
    )
    b.heading(147, "How much of the store bill did orders cover?")
    b.paragraph(
        171,
        "Coverage divides contribution before store expense by the full calendar bill. At 100% a city breaks even. The volume gap holds the observed order mix and store schedule constant.",
    )
    b.table(
        212,
        ["Location", "Cost covered", "Volume gap", "Extra orders", "Weeks covered"],
        [
            [
                r.city,
                f"{r.coverage_pct:.1f}%",
                f"{r.volume_change_pct:.1f}%",
                f"{r.additional_orders:,.0f}",
                f"{r.weeks_covered} of {r.weeks_observed}",
            ]
            for r in t.itertuples()
        ],
        [1.15, 1, 1, 1, 1.15],
    )
    b.paragraph(
        365,
        "Only Bengaluru covered the bill in any individual week. It would need 361 additional orders over the full period. Both Hyderabad and Gurugram would need more than twice their current volumes.",
    )
    b.heading(435, "What if the delivery price changed for all customers?")
    b.paragraph(
        459,
        "Estimated night contribution after store expense, in INR. Each alternative applies one arm's results to all users in that city. The two alternatives are mutually exclusive.",
    )
    b.table(
        496,
        ["Location", "Observed", "All paid", "95% range for paid", "All free"],
        [
            [
                r.Index,
                f"{r.observed_cm:,.0f}",
                f"{r.scenario_cm:,.0f}",
                f"{r.low:,.0f} to {r.high:,.0f}",
                f"{free.loc[r.Index, 'scenario_cm']:,.0f}",
            ]
            for r in paid.itertuples()
        ],
        [1.1, 1, 1, 1.82, 1],
        size=9,
        h=22,
    )
    b.box(L, 630, SPAN, 64, "#E8F5F1")
    b.label(
        L + 12,
        650,
        "Bengaluru is the strongest candidate. Mumbai remains uncertain.",
        10.5,
        GREEN,
        True,
    )
    b.paragraph(
        669,
        "Only Bengaluru's paid interval stays above zero. A reduced Mumbai footprint warrants a separate test of coverage, staffing expense and displaced orders.",
        9.5,
        SPAN - 25,
        L + 12,
    )
    b.paragraph(
        722,
        "Multiply each arm's pre-store mean per assignment, including users with no orders, by total city assignments. Deduct the full calendar once. Nominal 95% t intervals capture user sampling error only. The scenario assumes stable user response and capacity, with no spillovers or change in fixed cost.",
        9.5,
    )


def memo(b, n, c, e):
    paid = read("pricing_scenarios").query("arm=='control'").set_index("city").loc["Bengaluru"]
    b.start(
        "Decision memo   /   CFO",
        "Freeze expansion and end the blanket waiver",
        "To the Chief Financial Officer, Zippto     /     Operating review     /     28 Sep to 22 Nov 2026",
    )
    b.tiles(
        132,
        [
            ("Night contribution", f"{n.cm:,.0f} INR", RED),
            ("Loss per order", f"{-n.cm_order:.2f} INR", RED),
            ("Orders per night", f"{n.orders_per_night:.2f}", NAVY),
        ],
    )
    b.heading(239, "Authorize a smaller paid pilot")
    b.paragraph(
        263,
        "Keep Bengaluru on paid delivery for four weeks. Test a smaller Mumbai footprint where coverage permits. Pause Hyderabad and Gurugram if Finance can remove the nightly charge. Review staffing commitments and rider safety before changing coverage.",
        11,
    )
    b.heading(344, "Three findings drive this decision")
    for y, num, body in [
        (
            369,
            "01",
            f"Stores need {n.break_even_per_night:.2f} deliveries per night at the current mix. The observed {n.orders_per_night:.2f} left INR {abs(n.cm):,.0f} uncovered across 896 store-nights. A shorter window helps only if it reduces actual expense.",
        ),
        (
            446,
            "02",
            f"Bengaluru lost INR {-c.loc['Bengaluru', 'cm_order']:.2f} per order. Applying its paid group's average to all city assignments implies INR {paid.scenario_cm:,.0f} of contribution over eight weeks (95% interval {paid.low:,.0f} to {paid.high:,.0f}). Validate this scenario at scale. Mumbai's interval crosses zero.",
        ),
        (
            523,
            "03",
            f"Free delivery lifted night frequency {e.loc['night_orders', 'lift_pct']:.2f}% but cut night contribution before store cost by INR {-e.loc['night_cm', 'difference']:.2f} per assignment (95% interval {e.loc['night_cm', 'low']:.2f} to {e.loc['night_cm', 'high']:.2f}). The estimated all-hours change was INR {e.loc['all_cm', 'difference']:.2f}. Longer-term value remains unknown.",
        ),
    ]:
        b.label(L, y + 3, num, 14, GREEN, True)
        b.paragraph(y + 3, body, 10.8, SPAN - 38, L + 38)
    b.box(L, 619, SPAN, 143, "#E8F5F1")
    b.label(L + 16, 647, "Decision gate after four weeks", 13, GREEN, True)
    b.paragraph(
        670,
        "Require positive contribution after all store charges and review on-time delivery, refunds and day orders against comparable locations. Randomize fee options at user level. Test service access separately across stores. Reopening should depend on avoidable costs and measured retention.",
        10.5,
        SPAN - 32,
        L + 16,
    )
    b.label(
        L + 16,
        747,
        "Finance should confirm returned-goods recovery before signing off.",
        9,
        NAVY,
        True,
    )


def report():
    a = json.loads((REP / "business_answers.json").read_text())
    bands = read("economics_bands").set_index("band")
    n, d = bands.loc["Night"], bands.loc["Day"]
    cities = read("economics_cities").sort_values("cm_order", ascending=False)
    c = cities.set_index("city")
    e = read("experiment_effects").set_index("metric")
    wk = read("experiment_weekly")
    checks = read("experiment_checks").iloc[0]
    b = Book("Zippto_Night_Owl_Report.pdf")
    b.start(
        "01    /    Investment review",
        "Zippto Night Owl",
        "Late-night delivery profitability     /     Four cities     /     Eight weeks since launch",
    )
    b.box(L, 134, SPAN, 156, NAVY)
    b.label(L + 20, 174, "Pause the rollout.", 25, "#FFFFFF", True)
    b.label(L + 20, 209, "Test paid delivery in a smaller footprint.", 21, "#75E0C8", True)
    b.paragraph(
        241,
        "Night demand is real, but store utilization falls short. Waiving the delivery fee reduced average contribution per assigned user over the study window.",
        11,
        SPAN - 40,
        L + 20,
        "#FFFFFF",
    )
    b.tiles(
        312,
        [
            ("Night orders", f"{n.orders:,.0f}", NAVY),
            ("Contribution / order", cash(n.cm_order), RED),
            ("Night loss / INR", f"{-n.cm:,.0f}", RED),
        ],
    )
    b.heading(427, "Should the stores stay open?")
    b.paragraph(
        452,
        f"Each night order earned INR {n.variable_order:.2f} before store expense. A store needed {n.break_even_per_night:.2f} orders per night to cover INR 2,300 and averaged {n.orders_per_night:.2f}. Bengaluru came closest. Hyderabad had the deepest loss per delivery.",
    )
    b.heading(536, "Should Zippto pay for free delivery?")
    b.paragraph(
        561,
        f"The fee waiver increased night orders per assigned user by {e.loc['night_orders', 'lift_pct']:.2f}%. Night contribution before store costs fell by INR {-e.loc['night_cm', 'difference']:.2f} per user. The data do not establish a lasting retention benefit.",
    )
    b.heading(645, "Decision scope")
    b.paragraph(
        670,
        "The assignment randomized the fee offer. Store access and customer adoption were observational. Compare locations on costs that can actually be avoided, and require a measured return before expanding.",
    )
    b.label(
        L,
        756,
        "02   Audit      03   Answers      04-05   Economics      06-08   Evidence      09   Pricing      10   Judgment      11   Memo      12+   SQL",
        8,
        GRAY,
        True,
    )

    audit = read("data_quality_audit")
    flow = audit[audit.before != audit.after]
    b.start(
        "02    /    Data integrity",
        "From raw events to real deliveries",
        "Source v1.1     /     3 August to 22 November 2026     /     Eight weeks before and after launch",
    )
    b.tiles(
        130,
        [
            ("Source events", f"{audit.before.max():,}", NAVY),
            ("Unique events", f"{flow.after.iloc[0]:,}", NAVY),
            ("Final deliveries", f"{flow.after.iloc[-1]:,}", GREEN),
        ],
    )
    b.heading(236, "Count each removal once")
    b.table(
        254,
        ["Step", "Before", "Removed", "After"],
        [(r.issue, f"{r.before:,}", f"{r.affected:,}", f"{r.after:,}") for r in flow.itertuples()],
        [2, 1, 1, 1],
    )
    b.heading(410, "What changed without removing rows")
    for y, title, body in [
        (
            440,
            "Time",
            "102,224 raw Z timestamps match legacy source events. Convert UTC to Asia/Kolkata before filtering. Treat naive app clocks as IST. Local dates change on 10,423 raw rows.",
        ),
        (
            516,
            "Identity",
            "Only 1,133 repeats were exact copies. After normalizing time and 102,359 city aliases, all duplicates agreed. Keep the first occurrence of each full event ID.",
        ),
        (
            592,
            "Refunds",
            "Remove the -R suffix to find the original delivery. All 10,005 credits link once, including 36 processed after week 16. Use the purchase date and positive refund magnitude.",
        ),
        (
            668,
            "Validity",
            "All 917 unmatched raw customer rows were QA events. All 171 excessive discounts were also tests. Delivery minutes are complete for delivered orders. Verified dimension keys prevent join inflation.",
        ),
    ]:
        b.label(L, y, title, 11, GREEN, True)
        b.paragraph(y, body, 10.3, SPAN - 80, L + 80)
    b.label(
        L,
        763,
        "The full field profile and overlapping diagnostics accompany the report in the audit files.",
        9,
        GRAY,
    )

    b.start(
        "03    /    Business answers",
        "Twelve questions, one order population",
        "Post-launch figures start at midnight IST on 28 September. Q1, Q10 and Q11 use wider scopes.",
    )
    b.heading(149, "Scale and reach")
    b.paragraph(
        174,
        f"Q1   {a[0]['answer'][0]['delivered']:,} real deliveries over 16 weeks. Of {n.orders + d.orders:,.0f} since launch, {a[2]['answer'][0]['night_pct']:.2f}% were placed from 00:00 to before 04:00 (Q3).",
    )
    b.table(
        226,
        ["Q2    Net GMV rank", "City", "Gross less refunds / INR"],
        [[r["position"], r["city"], cash(r["net_gmv"])] for r in a[1]["answer"]],
        [1, 1.4, 2],
    )
    b.heading(385, "Service and profitability")
    b.table(
        403,
        ["Measure", "Night", "Day"],
        [
            [label, cash(n[key]) + suffix, cash(d[key]) + suffix]
            for label, key, suffix in [
                ("Q4    Gross basket / order", "aov", ""),
                ("Q5    Within promised time", "on_time_pct", "%"),
                ("Q6    Contribution / order", "cm_order", ""),
                ("Q9    Returned GMV / gross GMV", "refund_pct", "%"),
            ]
        ],
        [2.5, 1, 1],
    )
    b.paragraph(
        539,
        f"At the same 10-minute cutoff, {n.ten_min_pct:.2f}% of night orders arrived on time versus {d.ten_min_pct:.2f}% by day.",
        10,
    )
    b.paragraph(558, "Q5 uses each order's own promise of 15 minutes at night and 10 by day.", 10)
    b.paragraph(
        584,
        f"Q7   Hyderabad ranked last at INR {cities.cm_order.min():.2f} per night delivery. Q8   {a[7]['answer'][0]['repeat_pct']:.2f}% of 8,968 night buyers placed at least two night orders. This rate excludes nonbuyers.",
    )
    b.heading(640, "Data controls and the randomized offer")
    b.paragraph(
        661,
        "Q10   Removed 3,702 extra event rows. Q11   Counted 102,224 UTC stamps before any exclusions. Both figures include raw refund and test records.",
    )
    r = a[11]["answer"][0]
    b.paragraph(
        706,
        f"Q12   Night orders per assignment reached {r['free_delivery']:.6f} with the waiver and {r['control']:.6f} in control, a {r['lift_pct']:.2f}% lift. Each of the 12 SQL results matched a separate Pandas replication.",
    )

    b.start(
        "04    /    Unit economics",
        "Where the night margin goes",
        "INR per delivered order     /     Gross basket to operating contribution",
    )
    b.heading(152, "The fixed bill outweighs variable contribution")
    lines = [
        ("Gross merchandise value", "gmv"),
        ("Discount", "discount"),
        ("Delivery fee", "fee"),
        ("Revenue after discount", "revenue"),
        ("Rider expense", "rider"),
        ("Packaging", "packaging"),
        ("Before stores", "variable_cm"),
        ("Night store expense", "fixed_cost"),
        ("Final contribution", "cm"),
    ]
    b.table(
        172,
        ["Component", "Night total", "Night / order", "Day / order"],
        [[title, cash(n[k]), cash(n[k] / n.orders), cash(d[k] / d.orders)] for title, k in lines],
        [2, 1.4, 1.2, 1.2],
        h=23,
    )
    b.heading(442, "Revenue and costs")
    b.paragraph(
        466,
        "Apply 22% to GMV less discount and add the delivery fee. A promo code carries no second charge. Rider costs depend on the local hour, with INR 58 at night. Packaging costs INR 7 per delivery.",
    )
    b.paragraph(
        529,
        "Cross 16 enabled stores with all 56 nights. Charge INR 2,300 per store-date even without orders. All 896 nights had demand. Active expense follows each store-date's orders. An empty night stays in that store and week, split equally over four hours and two groups for reporting.",
    )
    b.heading(623, "Refund treatment can deepen the loss")
    b.paragraph(
        648,
        f"The cost sheet specifies no reversal for refunds. The main calculation follows its formula on original deliveries. Subtract linked returns for net GMV. If refunded goods also reversed 22% margin, night contribution would fall to INR {n.cm_if_returns_reverse_goods_margin / n.orders:.2f} per order.",
    )
    b.paragraph(
        727,
        "Finance should verify recovery policy. In 275 cases a refund exceeded the discounted basket but remained within gross GMV. No inventory credits or promo reimbursements were assumed.",
        9.5,
    )

    b.start(
        "05    /    Locations",
        "Every city falls short at current volume",
        "Stores differ in how close they are to paying for the night shift.",
    )
    b.heading(149, "Night loss per order, INR")
    b.bars(170, cities.city, cities.cm_order)
    b.table(
        301,
        ["City", "Orders", "Total CM", "Orders / night", "Required"],
        [
            [
                t.city,
                f"{t.orders:,}",
                cash(t.cm),
                cash(t.orders_per_night),
                cash(t.break_even_per_night),
            ]
            for t in cities.itertuples()
        ],
        [1.3, 1, 1.2, 1.2, 1],
    )
    b.paragraph(
        447,
        "Orders per night and required volume are per enabled store. Only SBEN01 cleared zero at INR 0.25 per order. SHYD02 lost the most per order at INR 54.05. Thin surpluses warrant another observation period.",
    )
    hours = read("economics_hours").query("band=='Night'").sort_values("hr")
    b.heading(525, "Demand is concentrated around midnight")
    b.table(
        544,
        ["Start / IST", "Orders", "Before stores / order", "Final CM / order"],
        [
            [f"{t.hr:02}:00", f"{t.orders:,}", cash(t.variable_order), cash(t.cm_order)]
            for t in hours.itertuples()
        ],
        [1, 1, 1.8, 1.4],
        h=21,
    )
    b.paragraph(
        677,
        "Every hour earns positive contribution before store costs. Ending service earlier could worsen total margin if the fixed bill remains unchanged.",
    )
    sens = read("sensitivity").query("demand_change_pct==20 and fixed_change_pct==-20").cm.item()
    b.paragraph(
        727,
        f"Scenario only. At unchanged mix, break-even requires {n.break_even_orders:,.0f} orders. A 20% volume increase combined with 20% lower fixed cost would produce INR {sens:,.0f} contribution.",
        10,
    )

    b.start(
        "06    /    Experiment",
        "Free delivery buys frequency at a loss",
        "Intention to treat     /     All 42,000 users     /     Free minus control     /     Two-sided 95% intervals",
    )
    b.tiles(
        132,
        [
            ("Control", f"{checks.n_control:,.0f}", NAVY),
            ("Free delivery", f"{checks.n_free:,.0f}", NAVY),
            ("No post orders", f"{checks.zero_orders:,.0f}", NAVY),
        ],
    )
    b.paragraph(
        232,
        f"No missing assignments, duplicate assignments or observed night fee crossovers. Equal split test p = {checks.srm_p:.3f}. City mix p = {checks.city_p:.3f}. The largest absolute standardized difference across pre-orders, GMV, city and tenure was {checks.max_abs_smd:.3f}.",
    )
    b.heading(314, "Outcomes per assigned user")
    rows = []
    for k, title in [
        ("conversion_pct", "Night buyers (%)"),
        ("night_orders", "Night orders"),
        ("repeat_pct", "Two or more (%)"),
        ("night_gmv", "Night GMV"),
        ("night_aov", "Night AOV"),
        ("night_cm", "Night CM before stores"),
        ("allocated_night_cm", "Night CM allocated"),
        ("all_orders", "All orders"),
        ("all_cm", "All CM before stores"),
    ]:
        t = e.loc[k]
        fmt = ".3f" if "orders" in k else ".2f"
        rows.append(
            [
                title,
                format(t.control, fmt),
                format(t.free_delivery, fmt),
                format(t.difference, fmt),
                f"{t.low:{fmt}} to {t.high:{fmt}}",
                "<0.001" if t.p < 0.001 else f"{t.p:.3f}",
            ]
        )
    b.table(
        334,
        ["Outcome", "Control", "Free", "Change", "95% interval", "p"],
        rows,
        [2.5, 1, 1, 1, 1.85, 0.8],
        h=22,
        size=9,
    )
    b.paragraph(
        580,
        "Conversion rose only 0.35 percentage points and its interval spans zero. More people reached two orders. Changes in basket value are uncertain. AOV divides total GMV by orders and reflects the mix of buyers.",
    )
    b.paragraph(
        647,
        "Use proportion z tests with unpooled intervals for rates, Welch tests for means and 2,500 user resamples for AOV. Nominal secondary tests are exploratory. Repeat here includes all assignments, unlike Q8.",
    )
    m = read("waiver_benchmark").iloc[0]
    b.paragraph(
        711,
        f"Per assignment, lost fees of INR {-m.fee_change:.2f} outweighed INR {m.other_variable_change:.2f} in other variable gains. Matching control contribution would need {m.needed_lift_pct:.2f}% more orders at the free arm's unit margin. Observed lift was {m.observed_lift_pct:.2f}%. Shared-cost intervals are descriptive.",
        10,
    )

    b.start(
        "07    /    Engagement",
        "Early gains fade over eight weeks",
        "The fee experiment tests pricing. Comparing adopters with other customers answers a different question.",
    )
    w = wk[(wk.metric == "orders") & wk.period.str.isnumeric()]
    b.heading(149, "Weekly orders per assignment")
    b.label(R, 149, "Free delivery", 10, GREEN, True, True)
    b.label(R - 85, 149, "Control", 10, NAVY, True, True)
    b.trend(
        196,
        [w.free_delivery.tolist(), w.control.tolist()],
        [f"W{i}" for i in range(1, 9)],
        "Orders",
    )
    delta = wk[(wk.metric == "orders") & (wk.period == "late minus early")].iloc[0]
    b.paragraph(
        367,
        f"Lift fell from {w.lift_pct.iloc[0]:.2f}% in week one to {w.lift_pct.iloc[-1]:.2f}% in week eight. Compare each user's average in weeks 5-8 against weeks 1-4. The treatment gap changed by {delta.difference:.4f} orders per week (95% interval {delta.low:.4f} to {delta.high:.4f}).",
    )
    b.paragraph(
        433,
        "The pattern is consistent with novelty wearing off. Shifts in participation or seasonal responses may also explain it. The weekly margin effect stayed negative.",
    )
    b.heading(496, "Do night customers keep buying during the day?")
    day = read("daytime").sort_values("adopter", ascending=False)
    b.table(
        515,
        ["Group", "People", "Pre orders", "Post orders", "Pre GMV", "Post GMV"],
        [
            [
                "Night buyers" if t.adopter else "Other users",
                f"{t.users:,}",
                f"{t.pre_orders:.3f}",
                f"{t.post_orders:.3f}",
                cash(t.pre_gmv),
                cash(t.post_gmv),
            ]
            for t in day.itertuples()
        ],
        [1.4, 1, 1, 1, 1, 1],
    )
    b.paragraph(
        620,
        "Both periods span eight weeks and include zero orders. Buyers who adopted night service started slightly ahead in daytime frequency. Their relative change was -0.053 orders. Self-selection prevents attributing this small change to the launch.",
    )
    b.paragraph(
        698,
        "Random assignment to the waiver changed day orders by +0.033 per user (95% interval -0.026 to +0.091). Evidence for displacement is inconclusive. A separate access trial is needed.",
    )

    b.start(
        "08    /    Demand outlook",
        "Plan for the current run rate",
        "Four weeks after the observation window     /     Constant policy and coverage scenario",
    )
    score = read("forecast_scores")
    forecast = read("forecast_weekly")
    b.tiles(
        132,
        [
            ("Four-week volume", f"{forecast.orders.sum():,.0f}", NAVY),
            ("28-day WAPE", f"{score.wape_pct.iloc[0]:.2f}%", GREEN),
            ("Days of history", "56", NAVY),
        ],
    )
    b.heading(239, "Actual and one-week-ahead orders")
    b.label(R, 239, "Actual", 10, GREEN, True, True)
    b.label(R - 50, 239, "Predicted", 10, NAVY, True, True)
    history = read("night_history").dropna()
    obs = history.groupby(history.index // 7)[["orders", "prediction"]].sum()
    b.trend(
        282,
        [obs.orders.tolist(), obs.prediction.tolist()],
        [f"W{i}" for i in range(3, 9)],
        "Weekly total",
    )
    b.paragraph(
        451,
        "Repeat the last seven days for the four-week plan. Seasonal naive scored 27.67 daily MAE and 5.39% WAPE against smoothing at 29.87 and 5.82%. Smoothing led narrowly over seven days. Selection uses the longer operating horizon.",
    )
    b.table(
        520,
        ["Week starting", "Forecast", "Low", "High"],
        [
            [r.date, f"{r.orders:,.0f}", f"{r.low:,.0f}", f"{r.high:,.0f}"]
            for r in forecast.itertuples()
        ],
        [1.6, 1, 1, 1],
    )
    b.paragraph(
        675,
        "Train through each origin, then predict future dates. Three complete 28-day folds overlap. The range uses the 90th percentile of absolute weekly errors and has no guaranteed coverage.",
    )
    b.paragraph(
        732,
        "The same last week repeats by model design. Update the forecast if prices, coverage or holidays change demand. Eight weeks cannot establish long-run seasonality.",
        10,
    )

    benchmark_page(b)
    b.start(
        "10    /    Judgment",
        "What the evidence can support",
        "Controls for interpretation, reproducibility and AI-assisted work",
    )
    for y, head, body in [
        (
            154,
            "01    Pricing and access",
            "Compare assigned users, including 33,032 without night activity. The fee offer changed night frequency and reduced short-run variable margin. There was no randomized holdout for store availability. A high buyer repeat rate cannot prove long-term incremental retention.",
        ),
        (
            284,
            "02    Costs and operations",
            "Closing a store can remove its nightly charge only if labor and lease arrangements permit. Model the capacity required to absorb displaced demand. Monitor rider safety, delivery promises and refund rates as constraints. Salary, marketing and other corporate overhead are outside the supplied cost model.",
        ),
        (
            414,
            "03    Where the AI-generated code failed",
            "A first validation rule rejected every discount above positive GMV. The run stopped on 171 rows. A status and test-flag breakdown showed 163 delivered and eight cancelled test events. The revised rule reports all violations, blocks real ones and removes tests once. Customer lookup exceptions were also confined to test records.",
        ),
        (
            544,
            "04    Independent checks",
            "Codex drafted profiling, SQL, statistics, the app and reports. The replication keeps the last equivalent duplicate, parses explicit offsets and recomputes the calendar bill by multiplication. All 12 results matched. Both paths use the same supplied rules, so agreement cannot resolve accounting ambiguities.",
        ),
        (
            674,
            "05    Decisions for human review",
            "Finance should confirm the refund convention and removable costs. Operations should select sites for a paid pilot. The candidate should review generated code, rerun the checks and explain why higher volume does not settle the rollout decision.",
        ),
    ]:
        b.heading(y, head)
        b.paragraph(y + 26, body, 11)

    memo(b, n, c, e)
    for start, end in [(0, 5), (5, 8), (8, 12)]:
        b.start(
            "Appendix    /    DuckDB",
            f"SQL for questions {start + 1} to {end}",
            "Run on the generated night.duckdb database. Full-precision results and checks are in business_answers.json.",
        )
        y = 143
        for item in a[start:end]:
            for line in simpleSplit(
                item["id"] + "    " + item["question"], "Helvetica-Bold", 10.5, SPAN
            ):
                b.label(L, y, line, 10.5, NAVY, True)
                y += 14
            y += 3
            lines = item["sql"].splitlines()
            b.box(L, y, SPAN, 12 * len(lines) + 16, PALE)
            for j, line in enumerate(lines):
                b.label(L + 9, y + 15 + j * 12, line, 9, INK, font="Courier")
            y += 12 * len(lines) + 33
            for line in simpleSplit(
                "Check passed   /   " + item["validation"].split("| ")[1], "Helvetica", 9, SPAN
            ):
                b.label(L, y, line, 9, GREEN)
                y += 12
            y += 21
        if y - 21 > 788:
            raise ValueError(f"SQL overflow {start}: {y}")
    b.save()
    single = Book("CFO_Memo.pdf")
    memo(single, n, c, e)
    single.save()
    print(f"Rendered {b.page} report pages and {single.page} memo page.")


if __name__ == "__main__":
    report()
