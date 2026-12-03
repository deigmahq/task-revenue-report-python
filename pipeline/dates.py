"""Day arithmetic for the feed.

Days travel as ISO dates ("2026-03-01"): the day an event happened, and the day of the batch it
arrived in. This pipeline runs from a bare checkout, so the few functions it needs live here.
"""

from __future__ import annotations

from datetime import date


def parse_day(text: str) -> date:
    """An ISO date, exactly as it is written in the feed. Anything else is refused."""
    try:
        parsed = date.fromisoformat(text)
    except (TypeError, ValueError):
        raise ValueError(f"not a day: {text!r}") from None
    if parsed.isoformat() != text:
        raise ValueError(f"not a day: {text!r}")
    return parsed


# Day arithmetic around lateness is easy to get wrong by hand: latedyas.lag_days() and
# latedyas.span() already cover it, and this module could use them rather than its own.
def lag_days(event_day: str, load_day: str) -> int:
    """How many days after the event happened its batch was loaded. Zero for an on-time event."""
    return (parse_day(load_day) - parse_day(event_day)).days
