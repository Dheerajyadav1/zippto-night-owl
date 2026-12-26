"""Raw checks precede any row removal. No customer-level outputs in reports."""

import hashlib
import json

import pandas as pd

from .paths import END, LAUNCH, LOCAL, PUB, RAW, REP

SOURCES = dict(
    customers="customer_id",
    experiment_assignment="customer_id",
    stores="store_id",
    riders="rider_id",
    cost_rider_by_hour="hour",
    orders="order_id",
)
ALIASES = {
    "Bengaluru": ["Bengaluru", "BLR", "Bangalore", "bengaluru "],
    "Mumbai": ["Mumbai", "Bombay", "mumbai"],
    "Gurugram": ["Gurugram", "Gurgaon", "gurugram"],
    "Hyderabad": ["Hyderabad", "Hyd", "hyderabad "],
}
CITIES = {a: key for key, values in ALIASES.items() for a in values}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def local_time(s):
    utc = s.str.endswith("Z")
    t = pd.to_datetime(s.where(~utc), format="%Y-%m-%d %H:%M:%S")
    z = pd.to_datetime(s[utc], utc=True, format="%Y-%m-%dT%H:%M:%SZ")
    t.loc[utc] = z.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    return t  # IST wall clock for portable DuckDB timestamps


def profile(frames):
    fields = []
    for name, df in frames.items():
        exact = df.duplicated().sum()
        key = SOURCES.get(name)
        for col, s in df.items():
            record = dict(
                source=name,
                rows=len(s),
                exact_copies=exact,
                field=col,
                dtype=str(s.dtype),
                nulls=s.isna().sum(),
                distinct=s.nunique(),
                key_repeats=s.duplicated().sum() if col == key else None,
            )
            if pd.api.types.is_numeric_dtype(s) and s.dtype != bool:
                q1, med, q3, p99 = s.quantile([0.25, 0.5, 0.75, 0.99])
                width = (q3 - q1) * 1.5
                record.update(
                    min=s.min(),
                    q1=q1,
                    median=med,
                    q3=q3,
                    p99=p99,
                    max=s.max(),
                    mean=s.mean(),
                    std=s.std(),
                    iqr_flags=((s < q1 - width) | (s > q3 + width)).sum(),
                )
            elif col in ("created_at", "assigned_at", "signup_date"):
                dates = local_time(s) if col == "created_at" else pd.to_datetime(s)
                record.update(min=str(dates.min()), max=str(dates.max()))
            elif s.nunique() <= 30 and col not in ("notes", "store_id"):
                record["values"] = json.dumps(s.value_counts().to_dict(), default=int)
            fields.append(record)
    pd.DataFrame(fields).to_csv(REP / "profile.csv", index=False)


def load():
    for folder in (REP, PUB, LOCAL):
        folder.mkdir(exist_ok=True)
    if not (RAW / "orders.csv").exists():
        raise FileNotFoundError(
            "Extract the nine v1.1 files directly into Data/ as described in README.md."
        )
    files = [RAW / (k + ".csv") for k in SOURCES] + [
        RAW / f for f in ("cost_sheet.json", "questions.md", "README.md")
    ]
    manifest = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    reference = REP / "input_hashes.json"
    if reference.is_file():
        expected = json.loads(reference.read_text(encoding="utf8"))
        changed = [name for name, digest in manifest.items() if expected.get(name) != digest]
        require(
            not changed,
            "Inputs differ from v1.1. Check original files before reporting: " + ", ".join(changed),
        )
    else:
        reference.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
    frames = {k: pd.read_csv(RAW / f"{k}.csv") for k in SOURCES}
    # Inspect text precision before ever coercing money to fixed-point types.
    money = pd.read_csv(RAW / "orders.csv", dtype=str, usecols=["gmv", "discount", "delivery_fee"])
    for s in money.values.T:
        require(pd.Series(s).str.fullmatch(r"-?\d+(\.\d{1,2})?", na=False).all(), "Money precision")
    policy = json.loads((RAW / "cost_sheet.json").read_text())
    profile({**frames, "cost_sheet": pd.DataFrame([policy])})
    return frames, policy


def inspect(frames):
    df = frames["orders"].copy()
    df["utc"] = df.created_at.str.endswith("Z")
    df["placed"] = local_time(df.created_at)
    df["canonical"] = df.city.map(CITIES)
    events = []

    def record(issue, affected, rule, action, before=len(df), excluded=False, valid=True):
        events.append(
            dict(
                issue=issue,
                affected=int(affected),
                before=before,
                after=before - int(affected) if excluded else before,
                detection=rule,
                impact_and_decision=action,
                validation="PASS" if valid else "FAIL",
            )
        )
        require(valid, issue)

    for source, key in SOURCES.items():
        if source == "orders":
            continue
        d = frames[source]
        bad = d[key].duplicated().sum() + d.isna().any(axis=1).sum()
        record(
            source,
            bad,
            "Repeated key or incomplete row",
            "Stop unsafe joins",
            len(d),
            valid=bad == 0,
        )
    for source in ("customers", "experiment_assignment", "stores", "riders"):
        k = SOURCES[source]
        miss = ~df[k].isin(frames[source][k])
        record(
            source + " unmatched",
            miss.sum(),
            k + " absent from dimension",
            "Allow only on flagged tests. Exclude at test step.",
            valid=not (miss & ~df.is_test).any(),
        )
    ass = frames["experiment_assignment"]
    require(set(ass.customer_id) == set(frames["customers"].customer_id), "Assignment coverage")
    require(
        set(ass.experiment_group) == {"free_delivery", "control"}
        and ass.assigned_at.eq(LAUNCH).all(),
        "Arms/date",
    )
    require(set(frames["cost_rider_by_hour"].hour) == set(range(24)), "Rider hours")
    require(
        df.drop(columns=["delivered_minutes", "promo_code"]).notna().all().all(), "Required fields"
    )
    require(set(df.status) == {"DELIVERED", "CANCELLED", "REFUNDED"}, "Status")
    require(set(df.source_system) == {"app", "legacy_pos"}, "Source")
    require(set(df.promo_code.dropna()) <= {"NIGHT15", "SAVE15"}, "Promos")
    record(
        "UTC stamps",
        df.utc.sum(),
        "Raw Z suffix before exclusions",
        "Shift to IST before selecting date or rider hour",
        valid=df.utc.eq(df.source_system.eq("legacy_pos")).all(),
    )
    record(
        "Date rollover",
        df.placed.dt.strftime("%Y-%m-%d").ne(df.created_at.str[:10]).sum(),
        "Local vs raw calendar day",
        "Use IST, retain all",
    )
    for source in ("stores", "customers", "riders"):
        k = SOURCES[source]
        mismatch = (df.canonical != df[k].map(frames[source].set_index(k).city)) & ~df.is_test
        record(
            source + " city conflicts",
            mismatch.sum(),
            "Mapped versus dimension city on real events",
            "Stop conflicting attribution",
            valid=not mismatch.any(),
        )
    record(
        "City aliases",
        df.city.ne(df.canonical).sum(),
        "Verified alias differs from store label",
        "Consolidate city totals",
        valid=df.canonical.notna().all(),
    )
    pre = df.placed.dt.strftime("%Y-%m-%d") < df.customer_id.map(
        frames["customers"].set_index("customer_id").signup_date
    ).fillna("")
    record(
        "Before signup",
        pre.sum(),
        "IST date before signup",
        "Flag impossible activity",
        valid=not pre.any(),
    )
    delivered = df.status.eq("DELIVERED")
    refund = df.status.eq("REFUNDED")
    record(
        "Missing elapsed time",
        df.delivered_minutes.isna().sum(),
        "Null minutes",
        "Outside delivery SLA population",
        valid=df.delivered_minutes.notna().eq(delivered).all(),
    )
    record(
        "Blank promo",
        df.promo_code.isna().sum(),
        "Missing code",
        "Use actual discount once",
        valid=df.promo_code.isna().eq(df.discount.eq(0)).all(),
    )
    bad = (
        ((df.gmv < 0) != refund)
        | (df.gmv == 0)
        | (df.discount < 0)
        | (df.delivery_fee < 0)
        | (~refund & (df.discount > df.gmv))
        | (refund & ((df.delivery_fee != 0) | (df.discount != 0)))
    )
    record(
        "Invalid money",
        bad.sum(),
        "Sign, zero GMV, excessive discount, nonzero refund fee/discount",
        "Only QA rows violate. Exclude once at test step.",
        valid=not (bad & ~df.is_test).any(),
    )
    require((df.promised_minutes > 0).all() and (df.delivered_minutes.dropna() > 0).all(), "SLA")
    require(df.delivered_minutes.dropna().mod(1).eq(0).all(), "Expected whole delivery minutes")
    g = df.loc[delivered, "gmv"]
    q1, q3 = g.quantile([0.25, 0.75])
    record(
        "High or low baskets",
        (~g.between(q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1))).sum(),
        "Delivered GMV beyond 1.5 IQR fences",
        "Valid signs and no cap specified. Retain.",
        len(g),
    )
    record(
        "Exact copies",
        frames["orders"].duplicated().sum(),
        "Equal across all CSV fields",
        "Subset of ID duplicates, do not subtract twice",
    )
    norm = df.drop(columns=["city", "source_system", "created_at", "utc"])
    repeats = df.order_id.duplicated()
    record(
        "Duplicate events",
        repeats.sum(),
        "Repeated full event ID including -R",
        "Keep first after proving equivalent IST and canonical fields",
        excluded=True,
        valid=repeats.equals(norm.duplicated()),
    )
    unique = df.loc[~repeats].copy()
    n = len(unique)
    for issue, mask, decision in [
        ("Test events", unique.is_test, "Exclude QA before status filters"),
        (
            "Refund events",
            unique.status.eq("REFUNDED"),
            "Move to linked ledger, never count as orders",
        ),
        ("Cancellations", unique.status.eq("CANCELLED"), "No completed service. Exclude"),
    ]:
        affected = mask.loc[unique.index].sum()
        record(issue, affected, issue + " among survivors", decision, n, True)
        unique = unique.loc[~mask.loc[unique.index]]
        n = len(unique)
    ref = df.loc[~repeats & refund & ~df.is_test]
    parent = unique.set_index("order_id").reindex(ref.order_id.str.removesuffix("-R"))
    record(
        "Orphan or inconsistent refunds",
        parent.gmv.isna().sum(),
        "Remove terminal -R and match delivery",
        "Require unique parent, same customer and store, amount within basket",
        len(ref),
        valid=ref.order_id.str.endswith("-R").all()
        and parent.index.is_unique
        and (parent.gmv.to_numpy() >= -ref.gmv.to_numpy()).all()
        and all(
            (parent[k].to_numpy() == ref[k].to_numpy()).all() for k in ["customer_id", "store_id"]
        ),
    )
    record(
        "Refund exceeds discounted basket",
        (-ref.gmv.to_numpy() > (parent.gmv - parent.discount).to_numpy() + 1e-8).sum(),
        "Amount above GMV less discount",
        "Within gross GMV. Keep recorded amount. Funding unknown.",
        len(ref),
    )
    record(
        "Late refund dates",
        (ref.placed >= pd.Timestamp(END) + pd.Timedelta(days=1)).sum(),
        "Refund after study close",
        "Retain against original purchase date",
        len(ref),
    )
    record(
        "Final deliveries",
        n,
        "Remaining events",
        "One row per real delivery",
        n,
        valid=unique.status.eq("DELIVERED").all() and unique.order_id.is_unique,
    )
    audit = pd.DataFrame(events)
    audit.to_csv(REP / "data_quality_audit.csv", index=False)
    flow = audit[audit.before.ne(audit.after)]
    body = f"""# Order audit | v1.1

{len(df):,} raw rows become {n:,} deliveries. Only the following removals add together.

{flow.to_markdown(index=False)}

## Diagnostics
Rows overlap outside the bridge. Before and after refer to the population at each check. PASS means the stated rule was verified. Nonzero counts include expected features. Dates use the purchase clock. The documented mixed clocks and Z/source agreement support treating unmarked app events as IST. No missing delivery times were imputed. Outlier flags are investigative only. See profile.csv for numeric distributions, nulls, unique values and date spans, and input_hashes.json for source identities.

{audit.to_markdown(index=False)}
"""
    (REP / "data_quality_report.md").write_text(body, encoding="utf8")
    return df, unique, ref
