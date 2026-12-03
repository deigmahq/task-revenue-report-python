"""The revenue ledger the finance system imports.

Each line carries the number of the warehouse row it was made from, and an export covers the rows
after the last one already sent, so the same row is never sent twice.
"""

from __future__ import annotations

import csv
import io
import sqlite3
from dataclasses import dataclass

from pipeline.warehouse import read_sql


@dataclass(frozen=True)
class LedgerLine:
    ref: str  # "RV-000012": the warehouse row this line was made from
    day: str
    account: str
    amount_cents: int


@dataclass(frozen=True)
class Export:
    lines: list[LedgerLine]
    through_row: int  # hand this back as `after_row` for the next export


def amount_text(cents: int) -> str:
    """The finance system reads plain decimals: 125000 -> '1250.00'."""
    sign = "-" if cents < 0 else ""
    whole, fraction = divmod(abs(cents), 100)
    return f"{sign}{whole}.{fraction:02d}"


def export_ledger(conn: sqlite3.Connection, after_row: int = 0) -> Export:
    """Ledger lines for every warehouse row after `after_row`, in the order the rows were stored."""
    rows = conn.execute(read_sql("ledger_rows.sql"), {"after_row": after_row}).fetchall()
    lines = [
        LedgerLine(ref=f"RV-{row_id:06d}", day=day, account=account, amount_cents=amount)
        for row_id, day, account, amount in rows
    ]
    through = rows[-1][0] if rows else after_row
    return Export(lines=lines, through_row=through)


def export_csv(conn: sqlite3.Connection, after_row: int = 0) -> str:
    """The same lines as the CSV the finance system imports."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["ref", "day", "account", "amount"])
    for line in export_ledger(conn, after_row).lines:
        writer.writerow([line.ref, line.day, line.account, amount_text(line.amount_cents)])
    return out.getvalue()
