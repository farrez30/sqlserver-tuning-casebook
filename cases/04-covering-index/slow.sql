SET NOCOUNT ON;
-- The 100 oldest open invoices before mid-2025, for the collections team.
SELECT TOP (100) invoice_id, customer_id, due_date, amount_due - amount_paid AS balance
FROM dbo.invoices
WHERE status = 'OPEN' AND due_date < '2025-06-30'
ORDER BY due_date, invoice_id;
