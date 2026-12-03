"""Load a directory of daily batches and print the revenue report.

python -m pipeline.cli samples/feed
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pipeline.feed import FeedError, read_feed
from pipeline.load import load_day
from pipeline.report import money, revenue_by_day
from pipeline.warehouse import connect


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pipeline.cli", description=__doc__.splitlines()[0])
    parser.add_argument("feed", type=Path, help="a directory of YYYY-MM-DD.jsonl batch files")
    parser.add_argument("--db", default=":memory:", help="warehouse file (default: in memory)")
    args = parser.parse_args(argv)

    conn = connect(args.db)
    try:
        for day, events in read_feed(args.feed):
            load_day(conn, day, events)
    except FeedError as problem:
        print(f"feed error: {problem}", file=sys.stderr)
        return 1

    print("day         events     revenue")
    for row in revenue_by_day(conn):
        print(f"{row.day}  {row.events:>6}  {money(row.amount_cents):>10}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
