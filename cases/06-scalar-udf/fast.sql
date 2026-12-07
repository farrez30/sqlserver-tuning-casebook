SET NOCOUNT ON;
-- The same logic as one aggregate joined once.
SELECT c.customer_id, ISNULL(b.balance, 0) AS open_balance
FROM dbo.customers c
LEFT JOIN (
    SELECT customer_id, SUM(amount_due - amount_paid) AS balance
    FROM dbo.invoices
    WHERE status = 'OPEN'
    GROUP BY customer_id
) b ON b.customer_id = c.customer_id
ORDER BY c.customer_id;
