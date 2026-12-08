# 04 Missing composite covering index

**Symptom.** "The 100 oldest open invoices" reads the whole invoices table to find them.

**What the plan shows:** a clustered index scan over all 250,000 invoices, a filter on `status` and `due_date`, and a Top N Sort. The only index on the table is on `customer_id`, which this query cannot use.

**Fix.** `CREATE INDEX ix_invoices_open_due ON dbo.invoices (status, due_date) INCLUDE (customer_id, amount_due, amount_paid)`. The query text does not change.
- `status` comes first because the query tests it with equality; `due_date` comes next because the query filters and sorts on it. The index is already in the order the query wants, so `TOP (100)` stops after 100 entries and no sort is needed.
- The `INCLUDE` columns make the index covering, so there are no key lookups into the table.

**Cost and alternatives.**
- Every insert and update on those columns now maintains one more index. On a write-heavy table, weigh that.
- If open invoices stay a small share of the table, a filtered index (`WHERE status = 'OPEN'`) is smaller. It only helps queries whose predicate matches the filter. Measured (`results/alternatives.md`): 2 reads against 3 for the composite index, same rows. With a parameterised `@status` the optimizer cannot use it without `OPTION (RECOMPILE)` (documented behaviour, not measured here).
- The missing-index DMVs would suggest something similar, but they ignore write cost and overlap with existing indexes. Treat their output as a hint and check it against the plan.
