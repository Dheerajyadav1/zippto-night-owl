from src.profiling import load, inspect
from src.database import build
from src.answers import answers
from src.economics import economics


from src.experiment import experiment


def main():
    frames, policy = load()
    raw, delivered, refunds = inspect(frames)
    print(f"{len(raw):,} events -> {len(delivered):,} deliveries, {len(refunds):,} refunds")
    with build(frames, policy, raw, delivered, refunds) as db:
        answers(db, frames, policy)
        economics(db, policy)
        experiment(db)


if __name__ == "__main__":
    main()
