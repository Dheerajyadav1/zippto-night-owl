from src.profiling import load, inspect
from src.database import build


def main():
    frames, policy = load()
    raw, delivered, refunds = inspect(frames)
    print(f"{len(raw):,} events -> {len(delivered):,} deliveries, {len(refunds):,} refunds")
    with build(frames, policy, raw, delivered, refunds) as db:
        print(db.sql("SELECT band,count(*) AS orders FROM post_orders GROUP BY ALL").df())


if __name__ == "__main__":
    main()
