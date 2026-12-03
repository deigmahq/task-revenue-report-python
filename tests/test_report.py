from pipeline.report import DayRevenue, money, revenue_by_day


def test_revenue_of_a_loaded_day(warehouse, load, make_event):
    load(
        "2026-03-01",
        [
            make_event("pay_01", "2026-03-01", 125_000, "acme"),
            make_event("pay_02", "2026-03-01", 48_000, "birch"),
        ],
    )
    assert revenue_by_day(warehouse) == [DayRevenue("2026-03-01", 2, 173_000)]


def test_days_come_back_oldest_first(warehouse, load, make_event):
    load("2026-03-02", [make_event("pay_03", "2026-03-02", 62_000, "acme")])
    load("2026-03-01", [make_event("pay_01", "2026-03-01", 91_500, "cobalt")])
    assert [row.day for row in revenue_by_day(warehouse)] == ["2026-03-01", "2026-03-02"]


def test_a_range_limits_the_days(warehouse, load, make_event):
    for day, number, cents in [("2026-03-01", 1, 10_00), ("2026-03-02", 2, 20_00)]:
        load(day, [make_event(f"pay_{number:02d}", day, cents)])
    assert revenue_by_day(warehouse, first="2026-03-02", last="2026-03-02") == [
        DayRevenue("2026-03-02", 1, 20_00)
    ]


def test_a_day_without_events_is_not_listed(warehouse):
    assert revenue_by_day(warehouse) == []


def test_money_is_written_in_units_with_thousands_separated():
    assert money(0) == "0.00"
    assert money(5) == "0.05"
    assert money(123_456) == "1,234.56"
    assert money(-250) == "-2.50"
