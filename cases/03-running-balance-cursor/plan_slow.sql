SET NOCOUNT ON;
-- Plan of the statement the cursor reads from. The loop around it, one INSERT
-- per row, is what costs the time and cannot be seen in a plan.
SELECT move_id, product_id, qty FROM dbo.stock_moves WHERE product_id <= 100 ORDER BY product_id, move_id;
