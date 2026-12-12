-- Punto de corte UTC: inicio inclusivo, fin exclusivo.
WITH closed AS (
    SELECT order_id, asset_id FROM work_orders
    WHERE status = 'closed' AND order_class = 'customer' AND closed_at >= :start AND closed_at < :end
), received AS (
    SELECT event_id, order_id,
           row_number() OVER (PARTITION BY event_id ORDER BY receipt_id) AS delivery
    FROM service_events
    JOIN closed USING (order_id)
    WHERE event_type = 'procedure_lookup' AND occurred_at >= :start AND occurred_at < :end
), eligible AS (
    SELECT DISTINCT order_id FROM received WHERE delivery = 1
)
SELECT (SELECT count(*) FROM closed) AS closed_orders,
       (SELECT count(*) FROM received) AS qualifying_events,
       (SELECT count(*) FROM received WHERE delivery = 1) AS interventions,
       count(*) AS eligible_orders,
       sum(coalesce(assets.candidate_right, 0)) AS conditionally_covered_orders,
       sum(coalesce(assets.live_right, 0)) AS live_permission_orders,
       sum(assets.asset_id IS NULL) AS eligible_unlinked_orders
FROM eligible
JOIN closed USING (order_id)
LEFT JOIN assets USING (asset_id);
