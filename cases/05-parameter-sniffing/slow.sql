SET NOCOUNT ON;
-- Start from an empty plan cache entry, then let a small customer compile the plan
-- (seek + one key lookup per order). Everything above MEASURE is warm-up.
EXEC sp_recompile N'dbo.usp_order_summary';
EXEC dbo.usp_order_summary @customer_id = 12345;
-- MEASURE
-- The wholesale account (a quarter of all orders) now reuses that plan.
EXEC dbo.usp_order_summary @customer_id = 1;
