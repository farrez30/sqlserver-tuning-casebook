CREATE OR ALTER FUNCTION dbo.fn_open_balance (@customer_id INT)
RETURNS DECIMAL(14,2)
WITH INLINE = OFF   -- pin the pre-2019 behaviour; see the case README
AS
BEGIN
    DECLARE @b DECIMAL(14,2);
    SELECT @b = SUM(amount_due - amount_paid)
    FROM dbo.invoices
    WHERE customer_id = @customer_id AND status = 'OPEN';
    RETURN ISNULL(@b, 0);
END
