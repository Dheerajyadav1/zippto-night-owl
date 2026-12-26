import pandas as pd
import pypdfium2 as pdf

from src.paths import PUB, REP


def test_report_layout():
    for path, expected in [("CFO_Memo.pdf", 1), ("Zippto_Night_Owl_Report.pdf", 14)]:
        with pdf.PdfDocument(REP / path) as doc:
            assert len(doc) == expected
            for page in doc:
                text = page.get_textpage().get_text_bounded()
                assert len(text) > 400 and "ZIPPTO" in text
                assert page.get_height() > page.get_width()


def test_deployed_grains(db):
    ledger = pd.read_parquet(PUB / "ledger.parquet")
    assert ledger.orders.min() >= 5
    for file in PUB.glob("*.parquet"):
        assert not {"order_id", "customer_id", "rider_id", "placed", "signup_date"}.intersection(
            pd.read_parquet(file)
        )
    h = pd.read_parquet(PUB / "hourly.parquet")
    assert "gmv" not in h
    keys = ["city", "store_id", "wk", "band", "arm", "hr"]
    assert not h.duplicated(keys).any()
    raw = db.sql("""SELECT city,store_id,wk,band,arm,hr,count(*) AS orders,
                  avg(variable_cm-fixed_cost) AS cm FROM post_orders GROUP BY ALL""").df()
    matched = raw.merge(h, on=keys, how="left")
    assert matched.cm_order.notna().eq(matched.orders >= 5).all()
    assert (matched.cm_order - matched.cm).abs().max() <= 0.005001
