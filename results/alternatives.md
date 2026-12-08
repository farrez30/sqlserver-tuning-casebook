| Case | Alternative | Logical reads | Elapsed (ms) |
|---|---|---:|---:|
| 04-covering-index | filtered index on due_date WHERE status = 'OPEN' | 2 | 3 |
| 05-parameter-sniffing | covering index on (customer_id) INCLUDE (status, total_amount) | 734 | 279 |
| 05-parameter-sniffing | OPTIMIZE FOR UNKNOWN | 225,592 | 491 |
| 06-scalar-udf | same scalar function with inlining allowed (SQL Server 2019+ default) | 768,420 | 2,446 |
| 06-scalar-udf | inline table-valued function with CROSS APPLY | 1,806 | 266 |
