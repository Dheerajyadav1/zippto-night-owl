"""Create a deployment ZIP from an explicit list, without Git, raw inputs or IDs."""

from zipfile import ZIP_DEFLATED, ZipFile

from src.paths import ROOT


def build_archive():
    paths = ["app.py", "requirements.txt", ".streamlit/config.toml"]
    paths += [
        f"src/{name}.py"
        for name in (
            "__init__",
            "paths",
            "economics",
            "benchmarks",
            "audience",
            "dashboard",
            "charts",
            "questions",
        )
    ]
    paths += [f"aggregates/{name}.parquet" for name in ("ledger", "hourly", "audience")]
    paths += [
        f"reports/{name}.csv"
        for name in (
            "business_answers",
            "data_quality_audit",
            "daytime",
            "economics_hours",
            "experiment_balance",
            "experiment_checks",
            "experiment_effects",
            "experiment_weekly",
            "forecast_daily",
            "forecast_scores",
            "forecast_weekly",
            "night_history",
            "operating_benchmarks",
            "pricing_scenarios",
            "waiver_benchmark",
        )
    ]
    paths += [
        "reports/business_answers.json",
        "reports/CFO_Memo.pdf",
        "reports/Zippto_Night_Owl_Report.pdf",
    ]
    target = ROOT / "Night_Owl_Dashboard.zip"
    staged = target.with_suffix(".staging.zip")
    with ZipFile(staged, "w", compression=ZIP_DEFLATED) as archive:
        for name in paths:
            archive.write(ROOT / name, name)
    with ZipFile(staged) as archive:
        if archive.testzip() or archive.namelist() != paths:
            raise RuntimeError("Invalid dashboard archive")
    staged.replace(target)
    print(f"{target.name} ready, {len(paths)} files")


if __name__ == "__main__":
    build_archive()
