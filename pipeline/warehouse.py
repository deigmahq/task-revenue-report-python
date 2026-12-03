"""The warehouse: one SQLite database and the SQL files that work on it."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from config import settings

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def read_sql(name: str) -> str:
    """The text of one file in sql/."""
    return (SQL_DIR / name).read_text(encoding="utf-8")


def connect(path: str | None = None) -> sqlite3.Connection:
    """Open the warehouse (an in-memory one for ':memory:') with its tables in place."""
    conn = sqlite3.connect(path or settings.WAREHOUSE_PATH)
    conn.executescript(read_sql("schema.sql"))
    return conn
