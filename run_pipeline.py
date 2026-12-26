from src.profiling import load, inspect
from src.database import build
from src.answers import answers
from src.economics import economics
from src.benchmarks import publish
from src.experiment import experiment
from src.audience import audience
from src.forecasting import extensions
from src.reporting import report


def main():
    frames, policy = load()
    raw, delivered, refunds = inspect(frames)
    print(f"{len(raw):,} events -> {len(delivered):,} deliveries, {len(refunds):,} refunds")
    with build(frames, policy, raw, delivered, refunds) as db:
        answers(db, frames, policy)
        ledger = economics(db, policy)
        publish(db, ledger)
        experiment(db)
        audience(db)
        extensions(db)
    report()


if __name__ == "__main__":
    main()
