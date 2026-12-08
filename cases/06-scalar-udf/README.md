# 06 Scalar function called once per row

**Symptom.** A balance list for 20,000 customers is slow, and the execution plan looks harmless: a scan of `customers` and a Compute Scalar.

**What happens.** The cost is inside `fn_open_balance`. It runs once per customer, and each call is its own query against `invoices`. Plans do not show work done inside a non-inlined scalar function, which is why the plan looks innocent. The session counter does count it: about 790,000 logical reads.

**Fix.** Aggregate once and join: `LEFT JOIN (SELECT customer_id, SUM(...) FROM invoices WHERE status = 'OPEN' GROUP BY customer_id)`. One pass over `invoices` and `customers`.

**About `WITH INLINE = OFF`.** From SQL Server 2019 (compatibility level 150) the engine can inline simple scalar functions into the calling query. The function here is pinned to `INLINE = OFF` to show the classic behaviour. I also measured the same function with inlining allowed (`results/alternatives.md`): `is_inlineable` is true on this server and the plan has no function call, but it builds an eager index spool over a scan of all 250,000 invoices. It read about 768,000 pages (2.4 s locally, 0.5 s in CI, against 0.6 s to 0.7 s for the per-row calls), so in this test inlining did not rescue the query, and the grouped join is still 400 times lighter in reads. Do not assume inlining is enough; look at the plan.

**An inline table-valued function** (`CROSS APPLY dbo.fn_open_balance_tvf(c.customer_id)`) is the version that keeps the logic reusable: 1,806 reads, the same as the hand-written join, with identical results.

**A trap while measuring.** The function's inner query is compiled on its first call and that plan is reused for all 20,000 calls. With customer 1 (the 75,000-order account) first in the list, the cached plan was a table scan, and the same query took over 33 million reads in one test run. That is case 05 hiding inside a function. `slow.sql` calls the function once for an ordinary customer before measuring, so the number reflects the ordinary plan and does not depend on call order.
