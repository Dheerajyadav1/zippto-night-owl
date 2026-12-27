from streamlit.testing.v1 import AppTest

from src.paths import ROOT
from src.questions import EXAMPLES, ask


def test_dashboard_navigation():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    assert app.metric[0].value == "173,726"
    comparison = app.dataframe[0].value.set_index("Metric")
    assert comparison.loc["Deliveries"].tolist() == ["144,383", "29,343", "-115,040"]
    assert comparison.loc["Within 10 minutes", "Night"] == "28.35%"
    assert comparison.loc["On time", "Night − day"] == "+13.73 pp"
    assert comparison.loc["Contribution / order", "Night − day"] == "−₹118.70"
    app.selectbox(key="band").set_value("Day").run()
    assert app.metric[0].value == "144,383" and not app.exception
    app.sidebar.button[0].click().run()
    for page in app.sidebar.radio[0].options:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception and not app.error
        if page == "Experiment Analysis":
            assert not app.sidebar.selectbox
            assert app.metric[0].value == "20,902"
    app.sidebar.radio[0].set_value("Executive Overview").run()
    for k, v in [
        ("city", "Bengaluru"),
        ("store_id", "SBEN01"),
        ("wk", 1),
        ("band", "Night"),
        ("arm", "control"),
    ]:
        app.selectbox(key=k).set_value(v).run()
        assert not app.exception
    assert app.metric[0].value == "162"
    app.selectbox(key="store_id").set_value("SBEN06").run()
    assert "No deliveries" in app.info[0].value
    app.sidebar.button[0].click().run()
    assert app.metric[0].value == "173,726"
    for key in ("city", "store_id", "band", "arm"):
        assert app.selectbox(key=key).value == "All"
    assert app.selectbox(key="wk").value == 0
    app.selectbox(key="band").set_value("Night").run()
    assert app.metric[0].value == "29,343" and app.metric[1].value == "−₹21.52"
    assert app.metric[3].value == "85.72%"


def test_restricted_answers():
    for q in EXAMPLES:
        assert ask(q)[1]
    assert ask("select customer_id from orders")[1] is None
    assert ask("Which city has the highest night margin?")[1] is None


def test_dashboard_benchmark_and_drilldown():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
    app.selectbox(key="city").set_value("Bengaluru").run()
    app.sidebar.radio[0].set_value("Unit Economics").run()
    assert not app.exception and not app.error
    target = next(t.value for t in app.dataframe if "Covered" in t.value.columns)
    assert target.iloc[0]["Store"] == "SBEN01"
    app.slider(key="demand").set_value(20).run()
    app.slider(key="cost").set_value(-20).run()
    assert any("₹1,84,701.13" in p.value for p in app.markdown)
    app.selectbox(key="arm").set_value("free_delivery").run()
    assert not app.slider and not app.exception
    app.sidebar.radio[0].set_value("Experiment Analysis").run()
    assert not app.sidebar.selectbox
    policies = next(t.value for t in app.dataframe if "All paid" in t.value.columns)
    assert policies.iloc[0]["All paid"] == "₹75,430.20"
    assert not app.error and not app.exception


def test_guided_questions_use_the_official_results():
    import json

    import pandas as pd

    from src.paths import REP
    from src.questions import answer_text

    exported = pd.read_csv(REP / "business_answers.csv").set_index("id")
    for item in json.loads((REP / "business_answers.json").read_text(encoding="utf8")):
        text, query = ask(item["id"])
        assert query == item["sql"]
        assert ask(item["question"]) == (text, query)
        assert exported.loc[item["id"], "answer"] == answer_text(item)
        assert answer_text(item) in text
    assert ask("Q13")[1] is None
    assert ask("Q6 plus any private orders")[1] is None
