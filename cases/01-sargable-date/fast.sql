SET NOCOUNT ON;
-- Same question as a half-open range on the bare column: an index seek.
SELECT status, COUNT(*) AS orders_count, SUM(total_amount) AS revenue
FROM dbo.orders
WHERE order_date >= '2025-03-01' AND order_date < '2025-04-01'
GROUP BY status
ORDER BY status;
