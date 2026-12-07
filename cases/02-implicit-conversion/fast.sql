SET NOCOUNT ON;
-- The parameter now has the column's type, so the comparison needs no conversion.
EXEC sp_executesql
    N'SELECT order_id, customer_id, order_date, total_amount FROM dbo.orders WHERE order_ref = @ref',
    N'@ref VARCHAR(20)',
    @ref = 'WEB-100123456';
