import plotly.express as px
import plotly.graph_objects as go

from .economics import sensitivity, summary

TEAL, NAVY, RED, BLUE = "#087f73", "#142745", "#ba414b", "#4875bc"


def styled(fig, height=330):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=15, r=22, t=36, b=28),
        font=dict(family="Arial", color=NAVY, size=13),
        legend=dict(orientation="h", y=1.04, x=0, yanchor="bottom"),
        separators=".,",
        hoverlabel=dict(bgcolor=NAVY, font_color="white"),
    )
    fig.update_yaxes(gridcolor="#e5ecf3", zerolinecolor="#9aabba")
    return fig


def waterfall(r):
    rate = (r.revenue - r.fee) / (r.gmv - r.discount)
    fig = go.Figure(
        go.Waterfall(
            x=[
                "Goods margin",
                "Promo effect",
                "Delivery fees",
                "Riders",
                "Packaging",
                "Stores",
                "Contribution",
            ],
            measure=["relative"] * 6 + ["total"],
            y=[r.gmv * rate, -r.discount * rate, r.fee, -r.rider, -r.packaging, -r.fixed_cost, 0],
            increasing_marker_color=TEAL,
            decreasing_marker_color=RED,
            totals_marker_color=NAVY,
            hovertemplate="%{x}<br>INR %{y:,.2f}<extra></extra>",
        )
    )
    return styled(fig)


def cost_mix(r):
    return styled(
        go.Figure(
            go.Pie(
                labels=["Riders", "Packaging", "Stores"],
                values=[r.rider, r.packaging, r.fixed_cost],
                hole=0.66,
                marker_colors=[BLUE, TEAL, NAVY],
                hovertemplate="%{label}<br>INR %{value:,.2f}<extra></extra>",
            )
        )
    )


def city_margin(df):
    c = summary(df, ["city"]).sort_values("cm_order")
    fig = go.Figure(
        go.Bar(
            x=c.cm_order,
            y=c.city,
            orientation="h",
            marker_color=[TEAL if n >= 0 else RED for n in c.cm_order],
            text=c.cm_order.round(2),
            textposition="auto",
            hovertemplate="%{y}<br>INR %{x:,.2f} / order<extra></extra>",
        )
    )
    return styled(fig)


def heat(df):
    z = df if "cm_order" in df else summary(df, ["city", "hr"])
    h = z.pivot(index="city", columns="hr", values="cm_order")
    h.columns = [f"{i:02d}:00" for i in h.columns]
    fig = px.imshow(
        h,
        aspect="auto",
        color_continuous_scale=[RED, "#f7f5ed", TEAL],
        color_continuous_midpoint=0,
        labels=dict(x="Order hour / IST", y="", color="INR / order"),
    )
    return styled(fig, 270)


def figures(df, hourly=None):
    r = summary(df).iloc[0]
    return {
        "Revenue to contribution · INR": waterfall(r),
        "Operating cost shares": cost_mix(r),
        "City contribution · INR / order": city_margin(df),
        "Hourly margin · INR / order": heat(df if hourly is None else hourly),
    }


def save_charts(data, path):
    parts = [
        '<!doctype html><meta charset="utf-8"><title>Night Owl economics</title>',
        "<style>body{max-width:980px;margin:auto;color:#142745;font:16px Arial}</style>",
        "<h1>Night economics | 28 Sep to 22 Nov 2026</h1>",
    ]
    n = data[data.band == "Night"]
    charts = figures(n)
    c = summary(n, ["city"])
    charts["Required vs observed orders per store-night"] = styled(
        px.bar(
            c,
            x="city",
            y=["orders_per_night", "break_even_per_night"],
            barmode="group",
            color_discrete_sequence=[NAVY, TEAL],
        )
    )
    z = sensitivity(summary(n).iloc[0]).pivot(
        index="demand_change_pct", columns="fixed_change_pct", values="cm"
    )
    charts["Scenario margin · INR"] = styled(
        px.imshow(
            z,
            color_continuous_scale=[RED, "white", TEAL],
            color_continuous_midpoint=0,
            aspect="auto",
            labels=dict(x="Change in fixed cost (%)", y="Demand change (%)"),
        )
    )
    for i, (title, fig) in enumerate(charts.items()):
        parts.extend(
            [
                f"<h2>{title}</h2>",
                fig.to_html(
                    full_html=False, include_plotlyjs="cdn" if not i else False, div_id=f"chart-{i}"
                ),
            ]
        )
    path.write_text("\n".join(parts), encoding="utf8")
