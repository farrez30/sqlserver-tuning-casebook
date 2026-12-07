SET NOCOUNT ON;
-- Running stock balance per product for the first 100 SKUs, built one
-- row at a time with a cursor and a loop.
CREATE TABLE #r (move_id INT NOT NULL PRIMARY KEY, product_id INT NOT NULL, qty INT NOT NULL, balance BIGINT NOT NULL);
DECLARE @move_id INT, @product_id INT, @qty INT, @prev_product INT = NULL, @bal BIGINT = 0;
DECLARE c CURSOR LOCAL FAST_FORWARD FOR
    SELECT move_id, product_id, qty FROM dbo.stock_moves WHERE product_id <= 100 ORDER BY product_id, move_id;
OPEN c;
FETCH NEXT FROM c INTO @move_id, @product_id, @qty;
WHILE @@FETCH_STATUS = 0
BEGIN
    IF @prev_product IS NULL OR @prev_product <> @product_id SET @bal = 0;
    SET @bal += @qty;
    SET @prev_product = @product_id;
    INSERT #r (move_id, product_id, qty, balance) VALUES (@move_id, @product_id, @qty, @bal);
    FETCH NEXT FROM c INTO @move_id, @product_id, @qty;
END
CLOSE c;
DEALLOCATE c;
SELECT move_id, product_id, qty, balance FROM #r ORDER BY move_id;
DROP TABLE #r;
