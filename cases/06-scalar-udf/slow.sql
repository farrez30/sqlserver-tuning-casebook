SET NOCOUNT ON;
-- Open balance for every customer through a scalar function: 20,000 calls.
SELECT customer_id, dbo.fn_open_balance(customer_id) AS open_balance
FROM dbo.customers
ORDER BY customer_id;
