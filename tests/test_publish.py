import json

from config import settings
from pipeline.publish import sync_request

DAY = "2026-03-01"


def test_the_request_carries_the_days_revenue_and_the_sync_credentials(warehouse, load, make_event):
    load(
        DAY,
        [make_event("pay_01", DAY, 125_000, "acme"), make_event("pay_02", DAY, 48_000, "birch")],
    )
    request = sync_request(warehouse, DAY)
    assert request["method"] == "PUT"
    assert request["url"] == f"{settings.WAREHOUSE_SYNC_URL}/daily-revenue/{DAY}"
    assert request["headers"] == {
        "Authorization": f"Bearer {settings.WAREHOUSE_SYNC_KEY}",
        "Content-Type": "application/json",
    }
    assert json.loads(str(request["body"])) == {
        "day": DAY,
        "events": 2,
        "amount_cents": 173_000,
    }


def test_a_day_without_events_is_sent_as_zero(warehouse):
    body = json.loads(str(sync_request(warehouse, DAY)["body"]))
    assert body == {"day": DAY, "events": 0, "amount_cents": 0}
