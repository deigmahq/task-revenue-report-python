"""Reading the event feed: one JSON-lines file per day, named after the day it was delivered."""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from pipeline.dates import parse_day


class FeedError(ValueError):
    """A line of the feed that cannot be loaded."""


@dataclass(frozen=True)
class Event:
    event_id: str
    account: str
    amount_cents: int
    event_day: str  # the day the payment happened, which can be earlier than its batch's day


def parse_event(line: str) -> Event:
    raw = json.loads(line)
    try:
        event = Event(
            event_id=str(raw["event_id"]),
            account=str(raw["account"]),
            amount_cents=raw["amount_cents"],
            event_day=raw["occurred_on"],
        )
    except KeyError as missing:
        raise FeedError(f"missing field {missing}") from None
    if not event.event_id or not event.account:
        raise FeedError("event_id and account are required")
    if not isinstance(event.amount_cents, int) or isinstance(event.amount_cents, bool):
        raise FeedError("amount_cents must be a whole number of cents")
    if event.amount_cents <= 0:
        raise FeedError("amount_cents must be positive")
    parse_day(event.event_day)
    return event


def read_batch(path: Path) -> tuple[str, list[Event]]:
    """The load day (the file's name) and the events of one batch file, in file order."""
    load_day = path.stem
    parse_day(load_day)
    events: list[Event] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            events.append(parse_event(line))
        except (ValueError, TypeError) as problem:
            raise FeedError(f"{path.name}:{number}: {problem}") from None
    return load_day, events


def read_feed(directory: Path) -> Iterator[tuple[str, list[Event]]]:
    """Every batch in a directory, oldest delivery first."""
    for path in sorted(directory.glob("*.jsonl")):
        yield read_batch(path)
