from __future__ import annotations

import sqlite3
from collections.abc import Callable, Iterator

import pytest

from pipeline import load as loader
from pipeline.feed import Event
from pipeline.load import LoadResult
from pipeline.warehouse import connect


@pytest.fixture
def warehouse() -> Iterator[sqlite3.Connection]:
    conn = connect(":memory:")
    yield conn
    conn.close()


@pytest.fixture
def make_event() -> Callable[..., Event]:
    """An event for `account`; by default it happened on the day of the batch it is put in."""

    def build(event_id: str, event_day: str, amount_cents: int, account: str = "acme") -> Event:
        return Event(
            event_id=event_id, account=account, amount_cents=amount_cents, event_day=event_day
        )

    return build


@pytest.fixture
def load(warehouse: sqlite3.Connection) -> Callable[[str, list[Event]], LoadResult]:
    """Load one batch into the warehouse: `load("2026-03-01", [event, ...])`."""

    def run(day: str, events: list[Event]) -> LoadResult:
        return loader.load_day(warehouse, day, events)

    return run
