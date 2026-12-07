-- Equality column first, then the column the query sorts and range-filters on.
-- The remaining columns are INCLUDEd so the query never touches the base table.
CREATE INDEX ix_invoices_open_due
    ON dbo.invoices (status, due_date)
    INCLUDE (customer_id, amount_due, amount_paid);
