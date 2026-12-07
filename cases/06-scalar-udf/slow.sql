SET NOCOUNT ON;
-- Warm-up: the function's inner query is compiled on its first call and the plan
-- is reused for every later call (the same effect as case 05). Calling it once for
-- an ordinary customer pins that plan, so the numbers do not depend on which
-- customer happens to come first.
SELECT dbo.fn_open_balance(12345);
-- MEASURE
-- Open balance for every customer through a scalar function: 20,000 calls.
SELECT customer_id, dbo.fn_open_balance(customer_id) AS open_balance
FROM dbo.customers
ORDER BY customer_id;
