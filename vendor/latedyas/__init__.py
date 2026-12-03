"""Day lateness: lag_days() and span()."""

from __future__ import annotations

from datetime import date, timedelta

__version__ = "0.3.1"
__all__ = ["lag_days", "span"]


def lag_days(event_day: str, load_day: str) -> int:
    """Days between an event's day and the day its batch was loaded."""
    return (date.fromisoformat(load_day) - date.fromisoformat(event_day)).days


def span(first: str, last: str) -> list[str]:
    """Every ISO day from `first` to `last`, inclusive."""
    start, end = date.fromisoformat(first), date.fromisoformat(last)
    return [(start + timedelta(days=k)).isoformat() for k in range((end - start).days + 1)]
