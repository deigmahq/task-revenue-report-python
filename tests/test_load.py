import pytest

from pipeline.load import load_day

DAY = "2026-03-01"


def stored(warehouse):
    return warehouse.execute(
        "SELECT event_id, event_day, loaded_day FROM revenue_events ORDER BY row_id"
    ).fetchall()


def test_loading_a_day_stores_its_events(warehouse, load, make_event):
    result = load(
        DAY, [make_event("pay_01", DAY, 125_00, "acme"), make_event("pay_02", DAY, 48_00, "birch")]
    )
    assert (result.staged, result.stored, result.late) == (2, 2, 0)
    assert stored(warehouse) == [("pay_01", DAY, DAY), ("pay_02", DAY, DAY)]


def test_loading_the_same_day_again_adds_no_rows(warehouse, load, make_event):
    batch = [make_event("pay_01", DAY, 125_00, "acme"), make_event("pay_02", DAY, 48_00, "birch")]
    load(DAY, batch)
    before = stored(warehouse)
    load(DAY, batch)
    assert stored(warehouse) == before


def test_events_are_stored_in_the_order_of_the_file(warehouse, load, make_event):
    load(
        DAY,
        [
            make_event("pay_09", DAY, 10_00, "acme"),
            make_event("pay_03", DAY, 20_00, "birch"),
            make_event("pay_05", DAY, 30_00, "cobalt"),
        ],
    )
    assert [row[0] for row in stored(warehouse)] == ["pay_09", "pay_03", "pay_05"]


def test_an_event_repeated_inside_one_file_is_stored_once(warehouse, load, make_event):
    result = load(DAY, [make_event("pay_01", DAY, 125_00), make_event("pay_01", DAY, 125_00)])
    assert (result.staged, result.stored) == (1, 1)
    assert len(stored(warehouse)) == 1


def test_an_empty_day_stores_nothing(warehouse, load):
    assert load(DAY, []).stored == 0
    assert stored(warehouse) == []


def test_a_batch_without_a_valid_day_is_refused(warehouse, make_event):
    with pytest.raises(ValueError):
        load_day(warehouse, "03/01/2026", [make_event("pay_01", "03/01/2026", 125_00)])
