from streamlit.testing.v1 import AppTest
from src.paths import ROOT
from src.questions import ask,EXAMPLES


def test_dashboard_navigation():
    app = AppTest.from_file(str(ROOT/"app.py"),default_timeout=60).run()
    assert app.metric[0].value=="173,726"
    comparison = app.dataframe[0].value.set_index("Metric")
    assert comparison.loc["Deliveries"].tolist()==["144,383","29,343","-115,040"]
    assert comparison.loc["On time","Night − day"]=="+13.73 pp"
    assert comparison.loc["Contribution / order","Night − day"]=="−₹118.70"
    app.selectbox(key="band").set_value("Day").run()
    assert app.metric[0].value=="144,383" and not app.exception
    app.sidebar.button[0].click().run()
    for page in app.sidebar.radio[0].options:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception and not app.error
        if page=="Experiment Analysis":
            assert not app.sidebar.selectbox
            assert app.metric[0].value=="20,902"
    app.sidebar.radio[0].set_value("Executive Overview").run()
    for k,v in [("city","Bengaluru"),("store_id","SBEN01"),("wk",1),("band","Night"),("arm","control")]:
        app.selectbox(key=k).set_value(v).run()
        assert not app.exception
    assert app.metric[0].value=="162"
    app.selectbox(key="store_id").set_value("SBEN06").run()
    assert "No deliveries" in app.info[0].value
    app.sidebar.button[0].click().run()
    assert app.metric[0].value=="173,726"
    app.selectbox(key="band").set_value("Night").run()
    assert app.metric[0].value=="29,343" and app.metric[1].value=="−₹21.52"
    assert app.metric[3].value=="85.72%"


def test_restricted_answers():
    for q in EXAMPLES:
        assert ask(q)[1]
    assert ask("select customer_id from orders")[1] is None
    assert ask("Which city has the highest night margin?")[1] is None
