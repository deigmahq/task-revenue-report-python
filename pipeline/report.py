"""The daily revenue report."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from pipeline.warehouse import read_sql


@dataclass(frozen=True)
class DayRevenue:
    day: str
    events: int
    amount_cents: int


def money(cents: int) -> str:
    """Amounts are kept in cents: 123456 -> '1,234.56'."""
    sign = "-" if cents < 0 else ""
    whole, fraction = divmod(abs(cents), 100)
    return f"{sign}{whole:,}.{fraction:02d}"


def revenue_by_day(
    conn: sqlite3.Connection, first: str = "0000-01-01", last: str = "9999-12-31"
) -> list[DayRevenue]:
    """Revenue per event day between two days (inclusive), oldest first."""
    rows = conn.execute(read_sql("daily_revenue.sql"), {"first": first, "last": last})
    return [DayRevenue(day=r[0], events=r[1], amount_cents=r[2]) for r in rows]
