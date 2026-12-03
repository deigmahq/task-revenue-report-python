-- The rows the accounts system has not been sent yet, oldest row first.
SELECT row_id, event_day AS day, account, amount_cents
FROM revenue_events
WHERE row_id > :after_row
ORDER BY row_id;
