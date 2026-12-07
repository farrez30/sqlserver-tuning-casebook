SET NOCOUNT ON;
-- One statement: a windowed SUM with an explicit ROWS frame.
SELECT move_id, product_id, qty,
       SUM(CAST(qty AS BIGINT)) OVER (PARTITION BY product_id ORDER BY move_id
                                      ROWS UNBOUNDED PRECEDING) AS balance
FROM dbo.stock_moves
WHERE product_id <= 100
ORDER BY move_id;
