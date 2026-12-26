"""Decision summaries for Streamlit. This module opens only grouped outputs."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from .benchmarks import operating_targets
from .charts import BLUE, NAVY, RED, TEAL, styled
from .paths import REP


def inr(x):
    if pd.isna(x):
        return "—"
    whole, dec = f"{abs(x):.2f}".split(".")
    suffix, head = whole[-3:], whole[:-3]
    while head:
        suffix, head = head[-2:] + "," + suffix, head[:-2]
    return ("−" if x < 0 else "") + "₹" + suffix + "." + dec


def decision(n, day, filters):
    """Keep total contribution and allocation assumptions explicit for each scope."""
    whole = all(filters[k] == "All" for k in ("city", "store_id", "arm")) and not filters["wk"]
    if whole:
        headline = "Pause expansion and test paid delivery in Bengaluru"
    elif n.cm >= 0:
        headline = "Night orders cover the allocated store cost"
    else:
        headline = "Night orders fall short of the allocated store cost"
    delta = f" · {inr(n.cm_order - day.cm_order)} versus day" if day is not None else ""
    color = "#ffa7a8" if n.cm < 0 else "#67e0c7"
    st.markdown(
        f"""
    <section class="decision">
        <div class="eyebrow">NIGHT SERVICE &nbsp; / &nbsp; {int(n.orders):,} DELIVERIES</div>
        <div class="decision-title">{headline}</div>
        <div class="decision-body">
            <div><small>Night contribution</small><strong style="color:{color}">{inr(n.cm)}</strong></div>
            <div><small>Per delivery</small><strong style="color:{color}">{inr(n.cm_order)}</strong></div>
            <div><small>Store cost covered</small><strong>{n.variable_cm / n.fixed_cost:.1%}</strong></div>
        </div>
        <div class="explain">{inr(n.variable_order)} earned before stores less {inr(n.fixed_cost / n.orders)}
        of store cost per order{delta}.</div>
    </section>""",
        unsafe_allow_html=True,
    )


def benchmark_view(d, filters):
    if filters["arm"] != "All":
        st.caption(
            "This group carries an allocated share of costs. Select both groups for operating thresholds."
        )
        return
    by = ["city"] if filters["city"] == "All" else ["store_id"]
    t = operating_targets(d, by)
    if t.empty:
        return
    st.subheader("How close is night service to break-even?")
    st.caption(
        "Orders per enabled store-night · Same calendar, basket mix and rider rates. The marker is the required volume."
    )
    fig = go.Figure()
    labels = t[by[0]]
    fig.add_bar(
        y=labels,
        x=t.orders_per_night,
        orientation="h",
        name="Observed",
        text=t.orders_per_night,
        texttemplate="%{text:.2f}",
        textposition="inside",
        marker_color=[TEAL if value >= 100 else BLUE for value in t.coverage_pct],
        hovertemplate="%{y} · %{x:.2f} orders per store-night<extra></extra>",
    )
    fig.add_scatter(
        x=t.break_even_per_night,
        y=labels,
        mode="markers+text",
        marker=dict(symbol="line-ns", size=23, line=dict(color=NAVY, width=3)),
        name="Break-even",
        text=t.break_even_per_night,
        texttemplate="%{text:.2f}",
        textposition="middle right",
        hovertemplate="Break-even · %{x:.2f}<extra></extra>",
    )
    styled(fig, max(210, 98 + 44 * len(t)))
    fig.update_layout(bargap=0.36)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(
        range=[0, 1.22 * max(t.break_even_per_night.max(), t.orders_per_night.max())],
        title="Orders per store-night",
    )
    st.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar": False})
    z = pd.DataFrame(
        {
            ("City" if by == ["city"] else "Store"): labels,
            "Covered": t.coverage_pct.map("{:.1f}%".format),
            "Volume gap": t.volume_change_pct.map("{:.1f}%".format),
            "Extra orders": t.additional_orders.map("{:,.0f}".format),
            "Night contribution": t.cm.map(inr),
        }
    )
    st.dataframe(z, hide_index=True, width="stretch")
    st.caption(
        "Coverage divides contribution before stores by the store bill. Extra orders round up over the selected period."
    )
    st.download_button(
        "Download night benchmarks",
        t.to_csv(index=False).encode("utf-8-sig"),
        "night_benchmarks.csv",
        "text/csv",
        key="benchmarks",
    )


def price_view():
    s = pd.read_csv(REP / "pricing_scenarios.csv")
    p = s[s.arm == "control"].set_index("city").sort_values("scenario_cm", ascending=False)
    free = s[s.arm == "free_delivery"].set_index("city")
    st.subheader("Would charging everyone cover the store bill?")
    st.caption("Eight-week scenario · All cities · Night contribution after store costs")
    display = pd.DataFrame(
        {
            "Observed mix": p.observed_cm.map(inr),
            "All paid": p.scenario_cm.map(inr),
            "Paid estimate · 95% interval": [
                f"{inr(a)} to {inr(b)}" for a, b in zip(p.low, p.high)
            ],
            "All free": free.scenario_cm.reindex(p.index).map(inr),
        }
    )
    st.dataframe(display.rename_axis("City").reset_index(), hide_index=True, width="stretch")
    st.write(
        "Only Bengaluru’s paid estimate clears zero across its interval. Mumbai’s crosses zero. "
        "Test the pricing change before committing to wider coverage."
    )
    with st.expander("How the pricing scenario works"):
        st.write(
            "For each city, multiply the arm’s average night contribution before stores by all assigned users, "
            "including nonbuyers. Subtract the full city calendar once. Each policy is a separate scenario."
        )
        st.write(
            "The 95% t intervals reflect sampling uncertainty in each arm mean. They assume stable demand response "
            "at scale and unchanged capacity. They exclude spillovers and future cost changes. City results are exploratory."
        )
        st.download_button(
            "Download both scenarios and intervals",
            s.to_csv(index=False).encode("utf-8-sig"),
            "pricing_scenarios.csv",
            "text/csv",
        )


def effect_chart(e):
    rows = e.loc[["night_cm", "day_cm", "all_cm"]]
    fig = go.Figure(
        go.Scatter(
            x=rows.difference,
            y=["Night", "Day", "All hours"],
            mode="markers",
            marker=dict(color=[RED if v < 0 else TEAL for v in rows.difference], size=11),
            error_x=dict(
                type="data",
                array=rows.high - rows.difference,
                arrayminus=rows.difference - rows.low,
                color=NAVY,
                thickness=2,
            ),
            customdata=rows[["low", "high"]].values,
            hovertemplate="%{y} · ₹%{x:.2f}<br>95% interval · ₹%{customdata[0]:.2f} to ₹%{customdata[1]:.2f}<extra></extra>",
        )
    )
    fig.add_vline(x=0, line_dash="dot", line_color=NAVY)
    styled(fig, 230)
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Change per assigned user before store costs (₹)")
    return fig


def show_effects(frame):
    """Use business units for human readers and keep full precision in the export."""
    names = {
        "conversion_pct": "Night conversion (%)",
        "night_orders": "Night orders / user",
        "repeat_pct": "Two or more night orders (%)",
        "night_gmv": "Night GMV / user",
        "night_aov": "Night basket value",
        "night_cm": "Night contribution / user",
        "allocated_night_cm": "Night after store cost / user",
        "all_orders": "All orders / user",
        "all_gmv": "Total GMV / user",
        "all_cm": "Total contribution / user",
        "allocated_all_cm": "Total after store cost / user",
        "day_orders": "Day orders / user",
        "day_cm": "Day contribution / user",
    }
    records = []
    for key, label in names.items():
        r = frame.loc[key]
        is_pct = key.endswith("_pct")
        fmt = "{:.3f}".format if "orders" in key else ("{:.2f}".format if is_pct else inr)
        records.append(
            {
                "Outcome": label,
                "Control": fmt(r.control),
                "Free": fmt(r.free_delivery),
                "Difference": fmt(r.difference) + (" pp" if is_pct else ""),
                "95% interval": f"{fmt(r.low)} to {fmt(r.high)}",
                "Lift": f"{r.lift_pct:+.2f}%" if pd.notna(r.lift_pct) else "—",
                "p-value": f"{r.p:.3f}" if r.p >= 0.001 else "<0.001",
            }
        )
    st.dataframe(pd.DataFrame(records), hide_index=True, width="stretch", height=496)


def waiver_view():
    m = pd.read_csv(REP / "waiver_benchmark.csv").iloc[0]
    st.subheader("What would it take for the waiver to pay for itself?")
    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("**Contribution change per assigned user**")
        block = pd.DataFrame(
            {
                "Component": [
                    "Delivery fees",
                    "Goods less riding and packing",
                    "Net change before stores",
                ],
                "Free minus control": [
                    inr(m.fee_change),
                    inr(m.other_variable_change),
                    inr(m.net_change),
                ],
            }
        )
        st.dataframe(block, hide_index=True, width="stretch")
    with right:
        st.markdown("**Orders needed to match control**")
        st.write(
            f"The free arm reached **{m.free_orders_per_user:.3f}** night orders per assignment. "
            f"It needed **{m.needed_orders_per_user:.3f}**, assuming each extra order earned the same margin."
        )
        st.caption(
            f"Volume lift needed {m.needed_lift_pct:.2f}% · Observed {m.observed_lift_pct:.2f}%"
        )
    st.caption(
        "This comparison holds store capacity fixed. Operating break-even also charges the full store bill."
    )
