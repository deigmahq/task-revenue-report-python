-- Revenue per event day, oldest first.
SELECT event_day AS day, COUNT(*) AS events, SUM(amount_cents) AS amount_cents
FROM revenue_events
WHERE event_day BETWEEN :first AND :last
GROUP BY event_day
ORDER BY event_day;
