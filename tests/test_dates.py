import pytest

from pipeline.dates import lag_days, parse_day


def test_an_event_loaded_on_its_own_day_is_not_late():
    assert lag_days("2026-03-01", "2026-03-01") == 0


def test_lateness_counts_whole_days():
    assert lag_days("2026-02-27", "2026-03-02") == 3


@pytest.mark.parametrize("bad", ["2026-3-1", "20260301", "2026-02-30", "", "tomorrow"])
def test_only_iso_days_are_accepted(bad):
    with pytest.raises(ValueError):
        parse_day(bad)
