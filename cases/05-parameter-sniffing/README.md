# 05 Parameter sniffing on a skewed column

**Symptom.** `usp_order_summary` answers in milliseconds for most customers and takes far longer for one of them. Restarting the service or clearing the cache "fixes" it for a while.

**What happens.** SQL Server compiles the procedure with the parameter value of the first call and caches the plan. In the test, customer 12345 (a handful of orders) goes first, so the plan is index seek + key lookup per order, which is right for 15 rows. Customer 1, a wholesale account with 75,012 of the 300,000 orders, then reuses it. The plan estimated 11 rows and got 75,012, doing one key lookup each (`results/plans/05-parameter-sniffing.slow.txt`).

**Fix applied.** `OPTION (RECOMPILE)` on the statement, so every call is planned for its own value. Customer 1 now gets a scan and aggregate.

**Alternatives, and when RECOMPILE is the wrong choice.**
- It adds compile CPU to every call. For a procedure called thousands of times a second with mostly similar values, that cost is not worth paying.
- `OPTIMIZE FOR UNKNOWN` uses an average-density estimate and gives one stable plan. Measured here it did not help: 225,592 reads, the same seek-and-lookup plan, because the average customer is small.
- Two procedures or an `IF` on a row-count threshold, each with its own statement, keep both plans cached.
- A covering index on `(customer_id) INCLUDE (status, total_amount)` removes the key lookups, so the cached seek plan is cheap for every customer. Measured: 734 reads locally and 589 in CI (the plan differs a little between machines), lower than `RECOMPILE` (2,065), with no compile cost per call. It costs index space and write overhead. In this test it is the better fix.
- Query Store can force a known-good plan without touching code.

**Reproducing it.** The warm-up half of `slow.sql` (everything above `-- MEASURE`) is what plants the small-customer plan. Without it you would be measuring a correct plan for customer 1.
