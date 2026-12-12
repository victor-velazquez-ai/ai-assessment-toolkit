-- Cuenta la primera sesión válida por clave y la ventana de atribución completa.
WITH canonical AS (
    SELECT r.*, a.cohort,
           row_number() OVER (PARTITION BY r.status_request_id ORDER BY r.queried_at, r.receipt_id) AS delivery
    FROM portal_receipts r
    JOIN accounts a USING (account_id)
    JOIN portal_orders o ON o.order_id = r.order_id AND o.account_id = r.account_id
    WHERE r.authenticated = 1 AND r.queried_at >= :start AND r.queried_at < :end
),
outcomes AS (
    SELECT cohort, CASE WHEN EXISTS (
        SELECT 1 FROM portal_resolutions p
        WHERE p.status_request_id = c.status_request_id
          AND p.resolved_at >= c.queried_at
          AND p.resolved_at <= datetime(c.queried_at, '+' || :hours || ' hours')
    ) AND NOT EXISTS (
        SELECT 1 FROM desk_tickets t
        WHERE t.status_request_id = c.status_request_id
          AND t.opened_at >= c.queried_at
          AND t.opened_at <= datetime(c.queried_at, '+' || :hours || ' hours')
    ) THEN 1 ELSE 0 END AS resolved
    FROM canonical c
    WHERE c.delivery = 1 AND datetime(c.queried_at, '+' || :hours || ' hours') <= :cutoff
)
SELECT cohort, count(*) AS valid_requests, sum(resolved) AS resolved_without_ticket,
       1.0 * sum(resolved) / count(*) AS rate
FROM outcomes GROUP BY cohort ORDER BY cohort DESC;
