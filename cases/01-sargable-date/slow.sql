SET NOCOUNT ON;
-- March 2025 revenue by status. Wrapping the column in YEAR()/MONTH() hides it
-- from the index on order_date, so SQL Server reads every entry.
SELECT status, COUNT(*) AS orders_count, SUM(total_amount) AS revenue
FROM dbo.orders
WHERE YEAR(order_date) = 2025 AND MONTH(order_date) = 3
GROUP BY status
ORDER BY status;
