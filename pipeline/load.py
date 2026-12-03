"""The daily load: one batch of events into the warehouse."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable
from dataclasses import dataclass

from config import settings
from pipeline.dates import lag_days, parse_day
from pipeline.feed import Event
from pipeline.warehouse import read_sql


@dataclass(frozen=True)
class LoadResult:
    load_day: str
    staged: int  # events in the batch, repeats inside the file counted once
    stored: int  # rows added to the warehouse
    late: int  # events in the batch that happened before its load day


def load_day(conn: sqlite3.Connection, load_day: str, events: Iterable[Event]) -> LoadResult:
    """Load one day's batch. Running the same batch again leaves the warehouse as it was."""
    parse_day(load_day)
    batch = list(events)
    with conn:
        conn.execute("DELETE FROM staged_events")
        conn.executemany(
            "INSERT OR IGNORE INTO staged_events (event_id, account, amount_cents, event_day) "
            "VALUES (?, ?, ?, ?)",
            [(e.event_id, e.account, e.amount_cents, e.event_day) for e in batch],
        )
        staged = conn.execute("SELECT COUNT(*) FROM staged_events").fetchone()[0]
        cursor = conn.execute(
            read_sql("load_day.sql"),
            {"load_day": load_day, "lookback_days": settings.DEDUP_LOOKBACK_DAYS},
        )
    late = sum(1 for e in batch if lag_days(e.event_day, load_day) > 0)
    return LoadResult(load_day=load_day, staged=staged, stored=cursor.rowcount, late=late)
