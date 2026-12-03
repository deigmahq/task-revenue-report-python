"""Handing the daily summary to the warehouse sync."""

from __future__ import annotations

import json
import sqlite3

from config import settings
from pipeline.report import revenue_by_day


def sync_request(conn: sqlite3.Connection, day: str) -> dict[str, object]:
    """The request that tells the warehouse sync what one day's revenue is.

    Only describes it; sending is the job runner's work.
    """
    events, amount_cents = 0, 0
    for row in revenue_by_day(conn, first=day, last=day):
        events, amount_cents = row.events, row.amount_cents
    body = {"day": day, "events": events, "amount_cents": amount_cents}
    return {
        "method": "PUT",
        "url": f"{settings.WAREHOUSE_SYNC_URL}/daily-revenue/{day}",
        "headers": {
            "Authorization": f"Bearer {settings.WAREHOUSE_SYNC_KEY}",
            "Content-Type": "application/json",
        },
        "body": json.dumps(body, sort_keys=True),
    }
