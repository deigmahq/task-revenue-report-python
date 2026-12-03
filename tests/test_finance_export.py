from finance.export import export_csv, export_ledger

D1, D2 = "2026-03-01", "2026-03-02"


def first_day(load, make_event):
    load(
        D1,
        [
            make_event("pay_01", D1, 125_000, "acme"),
            make_event("pay_02", D1, 48_000, "birch"),
            make_event("pay_03", D1, 91_500, "cobalt"),
        ],
    )


def second_day(load, make_event):
    load(
        D2,
        [make_event("pay_04", D2, 62_000, "acme"), make_event("pay_05", D2, 150_000, "birch")],
    )


def test_every_stored_row_becomes_one_ledger_line_numbered_by_its_row(warehouse, load, make_event):
    first_day(load, make_event)
    export = export_ledger(warehouse)
    assert [(x.ref, x.day, x.account, x.amount_cents) for x in export.lines] == [
        ("RV-000001", D1, "acme", 125_000),
        ("RV-000002", D1, "birch", 48_000),
        ("RV-000003", D1, "cobalt", 91_500),
    ]
    assert export.through_row == 3


def test_the_next_export_starts_after_the_last_row_sent(warehouse, load, make_event):
    first_day(load, make_event)
    sent = export_ledger(warehouse)
    second_day(load, make_event)
    export = export_ledger(warehouse, after_row=sent.through_row)
    assert [line.ref for line in export.lines] == ["RV-000004", "RV-000005"]
    assert export.through_row == 5


def test_an_export_with_nothing_new_keeps_the_position(warehouse, load, make_event):
    first_day(load, make_event)
    sent = export_ledger(warehouse)
    export = export_ledger(warehouse, after_row=sent.through_row)
    assert (export.lines, export.through_row) == ([], sent.through_row)


def test_a_day_that_is_loaded_again_is_not_sent_again(warehouse, load, make_event):
    first_day(load, make_event)
    sent = export_ledger(warehouse)
    first_day(load, make_event)  # the job is re-run after a failure
    assert export_ledger(warehouse, after_row=sent.through_row).lines == []


def test_a_day_that_is_loaded_again_keeps_its_line_numbers(warehouse, load, make_event):
    first_day(load, make_event)
    before = export_ledger(warehouse).lines
    first_day(load, make_event)
    assert export_ledger(warehouse).lines == before


def test_the_csv_carries_the_same_lines(warehouse, load, make_event):
    first_day(load, make_event)
    assert export_csv(warehouse) == (
        "ref,day,account,amount\n"
        "RV-000001,2026-03-01,acme,1250.00\n"
        "RV-000002,2026-03-01,birch,480.00\n"
        "RV-000003,2026-03-01,cobalt,915.00\n"
    )
