-- One row per stored event. row_id is the warehouse's own number for the row: it is assigned when
-- the row is first stored and is what other systems refer to.
CREATE TABLE IF NOT EXISTS revenue_events (
    row_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id     TEXT    NOT NULL,
    account      TEXT    NOT NULL,
    amount_cents INTEGER NOT NULL,
    event_day    TEXT    NOT NULL,
    loaded_day   TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS revenue_events_event_id ON revenue_events (event_id);
CREATE INDEX IF NOT EXISTS revenue_events_event_day ON revenue_events (event_day);

-- The batch being loaded, in file order. An event repeated inside one file is kept once.
CREATE TEMP TABLE IF NOT EXISTS staged_events (
    seq          INTEGER PRIMARY KEY,
    event_id     TEXT    NOT NULL UNIQUE,
    account      TEXT    NOT NULL,
    amount_cents INTEGER NOT NULL,
    event_day    TEXT    NOT NULL
);
