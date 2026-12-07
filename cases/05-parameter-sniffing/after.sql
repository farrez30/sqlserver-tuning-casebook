CREATE OR ALTER PROCEDURE dbo.usp_order_summary @customer_id INT
AS
BEGIN
    SET NOCOUNT ON;
    SELECT status, COUNT(*) AS orders_count, SUM(total_amount) AS revenue
    FROM dbo.orders
    WHERE customer_id = @customer_id
    GROUP BY status
    ORDER BY status
    OPTION (RECOMPILE);
END
