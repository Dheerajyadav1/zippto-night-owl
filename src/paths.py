from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Data"
LOCAL = ROOT / "processed"
REP = ROOT / "reports"
PUB = ROOT / "aggregates"
DB = LOCAL / "night.duckdb"
SQL = ROOT / "sql" / "business_questions"
LAUNCH = "2026-09-28"
END = "2026-11-22"
SCALE = 10_000  # ten-thousandths of one rupee
