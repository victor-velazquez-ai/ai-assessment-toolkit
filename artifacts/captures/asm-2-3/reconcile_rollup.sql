-- Los rollups por sucursal atribuyen una consulta a su sucursal de origen y de recepción.
WITH rollup AS (
    SELECT DISTINCT links.branch, e.order_id
    FROM service_events e
    JOIN branch_event_links links USING (event_id)
    WHERE e.reported_kind = 'procedure_lookup' AND e.occurred_at >= :start AND e.occurred_at < :end
),
orders AS (
    SELECT DISTINCT order_id FROM rollup
),
closed AS (
    SELECT w.order_id, w.order_class
    FROM orders JOIN work_orders w USING (order_id)
    WHERE w.status = 'closed' AND w.closed_at >= :start AND w.closed_at < :end
),
eligible AS (
    SELECT DISTINCT c.order_id
    FROM closed c JOIN service_events e USING (order_id)
    WHERE c.order_class = 'customer' AND e.event_type = 'procedure_lookup'
      AND e.occurred_at >= :start AND e.occurred_at < :end
)
SELECT (SELECT count(*) FROM rollup) AS branch_order_pairs,
       (SELECT count(*) FROM orders) AS distinct_order_keys,
       (SELECT count(*) FROM closed) AS closed_in_window,
       (SELECT count(*) FROM eligible) AS closed_eligible;
