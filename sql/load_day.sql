-- Append the staged events of one batch to the warehouse, in file order.
-- An event that is already stored for the days in the look-back window is not stored again.
INSERT INTO revenue_events (event_id, account, amount_cents, event_day, loaded_day)
SELECT s.event_id, s.account, s.amount_cents, s.event_day, :load_day
FROM staged_events AS s
WHERE NOT EXISTS (
    SELECT 1
    FROM revenue_events AS e
    WHERE e.event_id = s.event_id
      AND e.event_day >= date(:load_day, printf('-%d days', :lookback_days))
)
ORDER BY s.seq;
