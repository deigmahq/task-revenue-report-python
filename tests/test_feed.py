import json

import pytest

from pipeline.feed import FeedError, read_batch, read_feed


def line(**fields):
    base = {
        "event_id": "pay_01",
        "account": "acme",
        "amount_cents": 1000,
        "occurred_on": "2026-03-01",
    }
    return json.dumps({**base, **fields})


def test_a_batch_is_read_in_file_order_and_takes_its_day_from_the_name(tmp_path):
    path = tmp_path / "2026-03-02.jsonl"
    path.write_text(
        line(event_id="pay_02") + "\n\n" + line(event_id="pay_01", amount_cents=500) + "\n"
    )
    day, events = read_batch(path)
    assert day == "2026-03-02"
    assert [(e.event_id, e.amount_cents) for e in events] == [("pay_02", 1000), ("pay_01", 500)]


@pytest.mark.parametrize(
    "bad",
    [
        line(amount_cents=0),
        line(amount_cents="10.00"),
        line(occurred_on="yesterday"),
        line(account=""),
        '{"event_id": "pay_01"}',
    ],
)
def test_a_line_that_cannot_be_loaded_names_the_file_and_the_line(tmp_path, bad):
    path = tmp_path / "2026-03-01.jsonl"
    path.write_text(line() + "\n" + bad + "\n")
    with pytest.raises(FeedError, match=r"2026-03-01\.jsonl:2"):
        read_batch(path)


def test_a_feed_is_read_oldest_delivery_first(tmp_path):
    for name in ["2026-03-03", "2026-03-01", "2026-03-02"]:
        (tmp_path / f"{name}.jsonl").write_text(line() + "\n")
    assert [day for day, _ in read_feed(tmp_path)] == ["2026-03-01", "2026-03-02", "2026-03-03"]
