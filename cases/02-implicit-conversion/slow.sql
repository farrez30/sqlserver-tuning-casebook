SET NOCOUNT ON;
-- An app layer (or ORM) sends the web-shop reference as NVARCHAR, but the column
-- is VARCHAR. Under a SQL collation, SQL Server converts the column side to
-- NVARCHAR for every row, so the index on order_ref cannot be seeked.
EXEC sp_executesql
    N'SELECT order_id, customer_id, order_date, total_amount FROM dbo.orders WHERE order_ref = @ref',
    N'@ref NVARCHAR(20)',
    @ref = N'WEB-100123456';
