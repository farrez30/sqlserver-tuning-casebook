# 06 Scalar function called once per row

**Symptom.** A balance list for 20,000 customers takes tens of seconds, and the execution plan looks harmless: a scan of `customers` and a Compute Scalar.

**What happens.** The cost is inside `fn_open_balance`. It runs once per customer, and each call is its own query against `invoices`. Plans do not show work done inside a non-inlined scalar function, which is why the plan looks innocent. The session counter does count it: about 2.2 million logical reads.

**Fix.** Aggregate once and join: `LEFT JOIN (SELECT customer_id, SUM(...) FROM invoices WHERE status = 'OPEN' GROUP BY customer_id)`. One pass over `invoices` and `customers`.

**About `WITH INLINE = OFF`.** From SQL Server 2019 (compatibility level 150) the engine can inline simple scalar functions into the calling query automatically, which removes most of this penalty (documented by Microsoft; not measured in this repo). The function here is pinned to `INLINE = OFF` to show what happens when inlining does not apply: older versions or compatibility levels, or functions using constructs that block inlining such as loops or table variables. If your server is on 2019+ and your function inlines, check before rewriting; if it does not, the rewrite is the fix.

If you want to keep a reusable function, an inline table-valued function returning the aggregate is the version the optimizer can expand into the outer query.
