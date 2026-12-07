-- The "ordinary" indexes a team would have put in place already. Each case adds
-- or removes only what it needs on top of this.
SET NOCOUNT ON;
GO
CREATE UNIQUE INDEX ix_customers_code ON dbo.customers (customer_code);
CREATE INDEX ix_orders_customer   ON dbo.orders (customer_id);
CREATE INDEX ix_orders_order_date ON dbo.orders (order_date) INCLUDE (status, total_amount);
CREATE INDEX ix_orders_ref        ON dbo.orders (order_ref);
CREATE INDEX ix_invoices_customer ON dbo.invoices (customer_id);
CREATE INDEX ix_stock_product     ON dbo.stock_moves (product_id) INCLUDE (qty);
GO
UPDATE STATISTICS dbo.customers   WITH FULLSCAN;
UPDATE STATISTICS dbo.products    WITH FULLSCAN;
UPDATE STATISTICS dbo.orders      WITH FULLSCAN;
UPDATE STATISTICS dbo.invoices    WITH FULLSCAN;
UPDATE STATISTICS dbo.stock_moves WITH FULLSCAN;
GO
