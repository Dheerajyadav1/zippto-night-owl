import duckdb
import pytest

from src.paths import DB


@pytest.fixture(scope="session")
def db():
    with duckdb.connect(str(DB), read_only=True) as con:
        yield con
