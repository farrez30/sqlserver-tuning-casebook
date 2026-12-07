-- Deterministic synthetic data. No RAND(), NEWID() or CHECKSUM(): every value is
-- plain integer arithmetic on the row number, so two runs give identical rows.
SET NOCOUNT ON;
GO
SELECT TOP (500000) CAST(ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS BIGINT) AS n
INTO #n
FROM sys.all_objects a CROSS JOIN sys.all_objects b;
CREATE UNIQUE CLUSTERED INDEX ix_n ON #n (n);

-- customers: 20,000
INSERT dbo.customers (customer_id, customer_code, name, region, created_at)
SELECT n, 'CUST-' + RIGHT('00000' + CAST(n AS VARCHAR(10)), 5),
       N'Customer ' + CAST(n AS NVARCHAR(10)),
       CHOOSE(h3 % 8 + 1, 'JK', 'JB', 'JT', 'JI', 'BT', 'SM', 'KL', 'SL'),
       DATEADD(DAY, -(h2 % 1500), '2023-12-31')
FROM #n
CROSS APPLY (SELECT h1 = (n * 48271) % 2147483647) a
CROSS APPLY (SELECT h2 = (a.h1 * 48271 + 12345) % 2147483647) b
CROSS APPLY (SELECT h3 = (b.h2 * 48271 + 777) % 2147483647) c
WHERE n <= 20000;

-- products: 2,000
INSERT dbo.products (product_id, sku, name, unit_price)
SELECT n, 'SKU-' + RIGHT('0000' + CAST(n AS VARCHAR(10)), 4),
       N'Product ' + CAST(n AS NVARCHAR(10)),
       CAST(5 + (h2 % 200000) / 100.0 AS DECIMAL(12,2))
FROM #n
CROSS APPLY (SELECT h1 = (n * 48271) % 2147483647) a
CROSS APPLY (SELECT h2 = (a.h1 * 48271 + 12345) % 2147483647) b
WHERE n <= 2000;

-- orders: 300,000. A quarter of them belong to customer 1 (a large wholesale
-- account), the rest are spread over all customers. That skew matters for case 5.
INSERT dbo.orders (order_id, customer_id, order_ref, order_date, status, total_amount)
SELECT n,
       CASE WHEN h2 % 4 = 0 THEN 1 ELSE 1 + CAST(h3 % 20000 AS INT) END,
       'WEB-' + CAST(100000000 + n AS VARCHAR(12)),
       DATEADD(DAY, CAST(h2 % 731 AS INT), '2024-01-01'),
       CHOOSE(h3 % 10 + 1, 'SHIPPED', 'SHIPPED', 'SHIPPED', 'SHIPPED', 'SHIPPED',
                           'SHIPPED', 'NEW', 'NEW', 'CANCELLED', 'PAID'),
       CAST(10 + (h1 % 500000) / 100.0 AS DECIMAL(14,2))
FROM #n
CROSS APPLY (SELECT h1 = (n * 48271) % 2147483647) a
CROSS APPLY (SELECT h2 = (a.h1 * 48271 + 12345) % 2147483647) b
CROSS APPLY (SELECT h3 = (b.h2 * 48271 + 777) % 2147483647) c
WHERE n <= 300000;

-- invoices: one per order for the first 250,000 orders. ~8% still open.
INSERT dbo.invoices (invoice_id, order_id, customer_id, invoice_date, due_date, status, amount_due, amount_paid)
SELECT o.order_id, o.order_id, o.customer_id,
       DATEADD(DAY, 1 + CAST(h2 % 5 AS INT), o.order_date),
       DATEADD(DAY, 31 + CAST(h2 % 5 AS INT), o.order_date),
       s.status,
       o.total_amount,
       CASE s.status WHEN 'PAID' THEN o.total_amount
            WHEN 'OPEN' THEN CASE WHEN h3 % 3 = 0 THEN CAST(ROUND(o.total_amount * 0.4, 2) AS DECIMAL(14,2)) ELSE 0 END
            ELSE 0 END
FROM dbo.orders o
CROSS APPLY (SELECT h1 = (CAST(o.order_id AS BIGINT) * 48271) % 2147483647) a
CROSS APPLY (SELECT h2 = (a.h1 * 48271 + 999) % 2147483647) b
CROSS APPLY (SELECT h3 = (b.h2 * 48271 + 4242) % 2147483647) c
CROSS APPLY (SELECT status = CASE WHEN b.h2 % 100 < 8 THEN 'OPEN' WHEN b.h2 % 100 < 10 THEN 'VOID' ELSE 'PAID' END) s
WHERE o.order_id <= 250000;

-- stock moves: 500,000 over 2,000 products. IN is 40% of rows, OUT 60%.
INSERT dbo.stock_moves (move_id, product_id, move_date, move_type, qty)
SELECT n, 1 + CAST(h1 % 2000 AS INT),
       DATEADD(DAY, CAST(h2 % 731 AS INT), '2024-01-01'),
       t.move_type,
       CASE t.move_type WHEN 'IN' THEN 1 + CAST(h3 % 200 AS INT) ELSE -(1 + CAST(h3 % 50 AS INT)) END
FROM #n
CROSS APPLY (SELECT h1 = (n * 48271) % 2147483647) a
CROSS APPLY (SELECT h2 = (a.h1 * 48271 + 31337) % 2147483647) b
CROSS APPLY (SELECT h3 = (b.h2 * 48271 + 555) % 2147483647) c
CROSS APPLY (SELECT move_type = CASE WHEN b.h2 % 10 < 4 THEN 'IN' ELSE 'OUT' END) t
WHERE n <= 500000;

DROP TABLE #n;
GO
