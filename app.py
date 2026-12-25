"""Run with streamlit run app.py. Only aggregate files are opened here."""
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from src.paths import PUB, REP
from src.audience import select, cohorts
from src.economics import summary, scenario
from src.charts import styled, figures, TEAL, NAVY, RED, BLUE

st.set_page_config(page_title="Zippto Night Owl",page_icon=":material/bedtime:",layout="wide")
st.markdown("""<style>
.block-container{padding-top:4.6rem;padding-bottom:2rem;max-width:1550px}
h1,h2,h3{letter-spacing:-.03em} h1{font-size:2.05rem}
[data-testid=stSidebar] h2{color:#fff;font-size:1.6rem;padding-bottom:0}
[data-testid=stSidebar] [data-testid=stCaptionContainer]{color:#b9ccde}
[data-testid=stSidebar] [role=radiogroup] label{padding:6px 10px;border-radius:8px}
[data-testid=stSidebar] [role=radiogroup] label:has(input:checked){background:#234260}
[data-testid=stMetric]{background:#fff;border:1px solid #e2e9ef;border-radius:12px;padding:14px 16px}
[data-testid=stMetricValue]{font-size:clamp(1.15rem,1.7vw,1.85rem);font-weight:650}
[data-testid=stVerticalBlockBorderWrapper]{border-color:#e0e7ef}
.kicker{color:#08766b;font:bold 12px Arial;letter-spacing:.13em;text-transform:uppercase}
.callout{margin-bottom:16px;padding:16px 20px;border-radius:9px;border-left:4px solid #087b70;background:#e4f3f0;color:#153d3a}
</style>""",unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def read_data(stamp):
    return pd.read_parquet(PUB/"ledger.parquet"),pd.read_parquet(PUB/"audience.parquet")


def read(name):
    return pd.read_csv(REP/f"{name}.csv")


def inr(x):
    if pd.isna(x):
        return "—"
    whole,dec = f"{abs(x):.2f}".split(".")
    suffix = whole[-3:]
    head = whole[:-3]
    while head:
        suffix = head[-2:]+","+suffix
        head = head[:-2]
    return ("−" if x<0 else "")+"₹"+suffix+"."+dec


def cards(items):
    for col,(title,val) in zip(st.columns(len(items)),items):
        col.metric(title,val)


def note(message):
    st.markdown(f'<div class="callout">{message}</div>',unsafe_allow_html=True)


def chart(title,fig,caption=""):
    with st.container(border=True):
        st.markdown("**"+title+"**")
        if caption:
            st.caption(caption)
        st.plotly_chart(fig,theme=None,width="stretch",config={"displayModeBar":False})


def table(df):
    st.dataframe(df,hide_index=True,width="stretch")


def export(df,name):
    st.download_button("Download "+name.replace("_"," "),df.to_csv(index=False).encode("utf-8-sig"),
                       name+".csv","text/csv",icon=":material/download:")


def reset():
    for key in ["city","store_id","band","wk","arm","demand","cost"]:
        st.session_state.pop(key,None)


def filters(data):
    st.sidebar.markdown("#### Explore")
    city = st.sidebar.selectbox("City",["All",*sorted(data.city.unique())],key="city")
    stores = sorted(data[data.city==city].store_id.unique())
    if st.session_state.get("store_id","All") not in ["All",*stores]:
        st.session_state["store_id"]="All"
    store = st.sidebar.selectbox("Store",["All",*stores],disabled=city=="All",key="store_id",
                                 help="Choose a city to drill down to stores.")
    band = st.sidebar.selectbox("Hour band",["All","Night","Day"],key="band")
    week = st.sidebar.selectbox("Launch week",list(range(9)),key="wk",
        format_func=lambda i:f"W{i}  ·  {(pd.Timestamp('2026-09-28')+pd.Timedelta(weeks=i-1)):%d %b}" if i else "All")
    arm = st.sidebar.selectbox("Experiment group",["All","control","free_delivery"],key="arm")
    st.sidebar.button("Reset filters",on_click=reset,width="stretch")
    return dict(city=city,store_id=store,band=band,wk=week,arm=arm)


def line(z,y,label):
    return styled(px.line(z,x="wk",y=y,color="band",markers=True,
        labels={"wk":"Week since launch",y:label,"band":"Band"},color_discrete_map={"Day":BLUE,"Night":TEAL}))


def overview(d,r,c):
    night = d[d.band=="Night"]
    share = night.orders.sum()/r.orders
    cards([("Deliveries",f"{r.orders:,.0f}"),("Gross merchandise",inr(r.gmv)),("Net GMV",inr(r.net_gmv))])
    cards([("Basket value",inr(r.aov)),("Contribution",inr(r.cm)),("Per delivery",inr(r.cm_order))])
    cards([("Night share",f"{share:.2%}"),("Buyer repeat rate",f"{c.repeaters.sum()/c.buyers.sum():.2%}"),
           ("Within promise",f"{r.on_time_pct:.2f}%")])
    if len(night) and night.orders.sum():
        n = summary(night).iloc[0]
        note(f"Night deliveries contributed <b style='color:{RED if n.cm_order<0 else TEAL}'>{inr(n.cm_order)} per order</b> after {inr(n.fixed_cost)} in store costs. "
             f"Before those costs they earned {inr(n.variable_order)} each.")
    else:
        note(f"This selection contains day orders only. Day contribution was {inr(r.cm_order)} per order.")
    weekly = summary(d,["wk","band"]).sort_values("wk")
    a,b = st.columns(2)
    with a:
        chart("Delivered orders",line(weekly,"orders","Orders"),"Monday to Sunday · IST")
    with b:
        chart("Contribution per order",line(weekly,"cm_order","INR per delivery"),"Includes allocated store cost")
    st.subheader("Day and night")
    show_units(summary(d,["band"]),["band"])
    st.subheader("City performance")
    show_units(summary(d,["city"]),["city"])


def show_units(z,keys):
    display = z[keys+["orders","aov","net_gmv","cm","cm_order","on_time_pct"]].copy()
    for k in ["aov","net_gmv","cm","cm_order"]:
        display[k] = display[k].map(inr)
    display["on_time_pct"] = display.on_time_pct.map("{:.2f}%".format)
    display.columns = [k.replace("_"," ").title() for k in keys]+["Orders","AOV","Net GMV","Contribution","Per order","On time"]
    table(display)


def units(d,r,f):
    cards([("Before stores",inr(r.variable_cm)),("Store cost",inr(r.fixed_cost)),("Contribution",inr(r.cm))])
    st.caption("Goods margin is 22% of GMV. The discount reduces that margin by 22% of the recorded discount. Fees are added once.")
    hourly = pd.read_parquet(PUB/"hourly.parquet")
    if f["city"]=="All":
        hourly = hourly[hourly.city!="All"]
    else:
        hourly = hourly[hourly.city==f["city"]]
    for key in ["store_id","band","wk","arm"]:
        hourly = hourly[hourly[key]==f[key]]
    plots = list(figures(d,hourly).items())
    a,b = st.columns([1.6,1])
    with a:
        chart(*plots[0])
    with b:
        chart(*plots[1])
    chart(*plots[2],"All selected orders. Choose Night to isolate late service.")
    chart(*plots[3],"Hours with fewer than five orders are hidden. Each hour carries its share of store expense. Closing it may save nothing.")
    st.subheader("Stores by contribution per order")
    show_units(summary(d,["city","store_id"]).sort_values("cm_order"),["city","store_id"])
    st.subheader("Night break-even and sensitivity")
    n = summary(d[d.band=="Night"]).iloc[0]
    if not n.orders:
        st.info("Select a window with night orders for a break-even estimate.")
        return
    threshold = f"{n.break_even_orders:,.0f}" if pd.notna(n.break_even_orders) else "No finite volume"
    cards([("Observed orders",f"{n.orders:,.0f}"),("Break-even orders",threshold),
           ("Margin before stores / order",inr(n.variable_order))])
    st.caption("Scenario only. Basket mix, conversion economics and per-order costs stay constant. Group slices use allocated costs.")
    a,b = st.columns(2)
    demand = a.slider("Demand change (%)",-50,100,0,5,key="demand")
    cost = b.slider("Store cost change (%)",-50,50,0,5,key="cost")
    note(f"At {demand:+d}% demand and {cost:+d}% store costs, estimated night contribution is <b>{inr(scenario(n,demand,cost))}</b>.")


def customers(c,r,f):
    buyers = c.buyers.sum()
    cards([("Unique buyers",f"{buyers:,}"),("Repeat buyers",f"{c.repeaters.sum():,}"),
           ("Repeat rate",f"{c.repeaters.sum()/buyers:.2%}"),("Orders / buyer",f"{r.orders/buyers:.2f}")])
    st.subheader("First purchase cohorts")
    st.caption("First matching week in the selected window. Repeat counts at least two matching deliveries. "
               "Next-week retention requires an observed following week in the window.")
    retention = (100*c.next_week/c.buyers).where((c.first_week<8)&(f["wk"]==0))
    c = c.assign(retention=retention)
    chart("Buyers entering each cohort",styled(px.bar(c,x="first_week",y="buyers",color_discrete_sequence=[TEAL],
          labels={"first_week":"First matching week","buyers":"Customers"})))
    c["retention"] = c.retention.map(lambda v:"Unobserved" if pd.isna(v) else f"{v:.1f}%")
    table(c[["first_week","buyers","repeaters","retention"]])


    st.subheader("Daytime shopping by night adoption")
    st.caption("Full 16-week study · All assignments · Two eight-week periods, independent of operational filters.")
    t = read("daytime")
    t["adopter"] = t.adopter.map({True:"Night buyer",False:"No night order"})
    table(t.round(3))
    st.write("Night buyers started slightly more active. Day order rates converged after launch. "
             "Self-selection prevents a causal claim about substitution.")


def forecast_page():
    from src.questions import ask, EXAMPLES
    st.caption("All cities · Both arms · Night only · Assumes unchanged service and pricing")
    h = read("night_history")
    f = read("forecast_daily")
    w = read("forecast_weekly")
    scores = read("forecast_scores")
    cards([("Next four weeks",f"{w.orders.sum():,.0f} orders"),("Selected model",scores.model.iloc[0]),
           ("28-day WAPE",f"{scores.wape_pct.iloc[0]:.2f}%")])
    series = pd.concat([h.rename(columns={"orders":"Observed","prediction":"One week ahead"}),
                        f.rename(columns={"orders":"Projection"})])
    chart("Daily night demand",styled(px.line(series,x="date",y=["Observed","One week ahead","Projection"],
          color_discrete_sequence=[NAVY,TEAL,"#d68a25"],labels={"value":"Deliveries","variable":"","date":""})))
    table(w.round(1))
    st.caption("Monday week starts. Low and high use the 90th percentile of absolute weekly backtest errors. "
               "Three overlapping four-week folds give limited precision. These are planning ranges.")
    with st.expander("Rolling validation"):
        table(scores.round(3))
        st.write("Smallest 28-day WAPE wins. The seasonal baseline repeats the last seven days. "
                 "Additive smoothing estimates a level and seven-day cycle. Eight weeks cannot capture yearly patterns.")
    export(w,"forecast_weekly")
    st.subheader("Ask the Data")
    st.caption("Local question matcher · Full post-launch study · No external AI service")
    q = st.selectbox("Try a question",EXAMPLES)
    custom = st.text_input("Or type a supported question")
    message,source = ask(custom or q)
    with st.chat_message("assistant"):
        st.write(message)
        if source:
            st.code(source,language="sql" if "SELECT" in source else "text")


def experiment_page():
    e = read("experiment_effects").set_index("metric")
    checks = read("experiment_checks").iloc[0]
    w = read("experiment_weekly")
    st.caption("Fixed study population · Both arms · All cities · All eight weeks. Operational filters do not apply.")
    cards([("Control",f"{checks.n_control:,.0f}"),("Free delivery",f"{checks.n_free:,.0f}"),
           ("Zero night orders",f"{checks.zero_night:,.0f}")])
    note(f"Free delivery lifted night orders per user by <b>{e.loc['night_orders','lift_pct']:.2f}%</b>. "
         f"Night contribution before store costs fell by <b>{inr(-e.loc['night_cm','difference'])}</b> per assignment. "
         "The conversion interval includes zero.")
    st.subheader("Effect per assignment")
    st.caption("Free minus control · 95% intervals on differences · Rates in %, differences in percentage points. "
               "AOV uses total night GMV divided by orders. Negative control means have no reported relative lift.")
    z = e.reset_index().drop(columns=["n_control","n_free"])
    z["metric"] = z.metric.str.replace("_"," ").str.replace("cm","contribution").str.title()
    z["95% interval"] = [f"{l:.4f} to {h:.4f}" for l,h in zip(z.low,z.high)]
    z["p"] = z.p.map(lambda p:"<0.001" if p<.001 else f"{p:.3f}")
    table(z[["metric","control","free_delivery","difference","lift_pct","95% interval","p","method"]].round(4))
    st.caption("Contribution is before shared store costs unless marked allocated. AOV resamples whole users. "
               "Nominal p < 0.05 is an exploratory signal. Secondary comparisons are unadjusted.")
    st.subheader("Does the effect last?")
    metric = st.radio("Weekly outcome",["orders","margin","conversion"],horizontal=True)
    g = w[(w.metric==metric)&w.period.str.isnumeric()]
    label = {"orders":"Orders / user","margin":"INR before stores / user","conversion":"Conversion (%)"}[metric]
    chart(label,styled(px.line(g,x="period",y=["control","free_delivery"],markers=True,
          labels={"period":"Launch week","value":label,"variable":"Arm"},color_discrete_sequence=[NAVY,TEAL])))
    table(w[w.metric==metric].drop(columns=["method","metric"]).round(5))
    st.caption("Early and late are four-week averages per person. The final row compares within-person changes across groups.")
    with st.expander("Assignment and baseline checks"):
        st.write(f"Equal allocation test p = {checks.srm_p:.3f}. City mix p = {checks.city_p:.3f}. "
                 f"Fee exceptions = {checks.crossover_flags:.0f}. Maximum absolute standardized difference = {checks.max_abs_smd:.3f}.")
        table(read("experiment_balance").round(4))
    export(e.reset_index(),"experiment_effects")


def quality():
    audit = read("data_quality_audit")
    cards([("Raw events",f"{audit.before.max():,}"),("Delivered",f"{audit.after.iloc[-1]:,}"),
           ("Duplicate rows",f"{audit.loc[audit.issue=='Duplicate events','affected'].item():,}")])
    st.caption("Official scopes are fixed. Only the removals below are additive.")
    table(audit[audit.before!=audit.after][["issue","before","affected","after"]])
    with st.expander("All audit checks"):
        table(audit)
        export(audit,"data_quality_audit")
    st.subheader("Twelve business answers")
    for a in json.loads((REP/"business_answers.json").read_text()):
        with st.expander(a["id"]+"  ·  "+a["question"]):
            st.caption(a["filters"])
            table(pd.DataFrame(a["answer"]))
            st.write(a["calculation"],a["interpretation"])
            st.code(a["sql"],language="sql")
            st.caption(a["validation"])
    st.download_button("Download all answers and SQL",(REP/"business_answers.csv").read_bytes(),
                       "business_answers.csv","text/csv")


def main():
    pages = ["Executive Overview","Unit Economics","Experiment Analysis","Customer Behaviour","Data Quality & Answers","Forecast & AI Insights"]
    with st.sidebar:
        st.markdown("## Zippto Night Owl")
        st.caption("Late-Night Delivery Intelligence")
        page = st.radio("Workspace",pages,label_visibility="collapsed")
        st.divider()
    st.markdown('<div class="kicker">Operations &nbsp; / &nbsp; 28 Sep – 22 Nov 2026 &nbsp; / &nbsp; IST</div>',unsafe_allow_html=True)
    st.title(page)
    if page==pages[2]:
        experiment_page()
    elif page==pages[4]:
        quality()
    elif page==pages[5]:
        forecast_page()
    else:
        data,cube = read_data(tuple((PUB/f).stat().st_mtime_ns for f in ["ledger.parquet","audience.parquet"]))
        f = filters(data)
        st.caption("  ·  ".join(f"{name} {value or 'All'}" for name,value in
                            zip(["City","Store","Band","Week","Group"],f.values())))
        d = select(data,f)
        if not d.orders.sum():
            st.info("No deliveries match this selection. Try another store, band or week.")
            if d.fixed_cost.sum():
                st.write("Allocated idle cost",inr(summary(d).iloc[0].fixed_cost))
            return
        r = summary(d).iloc[0]
        c = cohorts(cube,f)
        if page==pages[0]:
            overview(d,r,c)
        elif page==pages[1]:
            units(d,r,f)
        else:
            customers(c,r,f)
        export(summary(d,["city","store_id","wk","band","arm"]),"filtered_economics")
    with st.expander("Metric definitions and scope"):
        st.write("Real deliveries only. Night starts at midnight and ends before 04:00 IST. "
                 "Net GMV subtracts linked refunds. AOV uses gross basket. On time includes equality with the promise. "
                 "Repeat means 2+ orders among matching buyers. Select Night for the official night repeat rate.")
        st.write("Contribution uses 22% of discounted GMV plus fees less hourly rider cost, ₹7 packaging and ₹2,300 "
                 "per enabled store-night. Refunds enter net GMV and return rates. See the report for a margin sensitivity. "
                 "Active costs follow orders. Idle costs split evenly over hours and arms. Group slices are descriptive.")


if __name__=="__main__":
    try:
        main()
    except (FileNotFoundError,KeyError,pd.errors.EmptyDataError) as exc:
        st.error(f"Missing or inconsistent aggregate files. Restore the dashboard bundle or run python run_pipeline.py. {exc}")
