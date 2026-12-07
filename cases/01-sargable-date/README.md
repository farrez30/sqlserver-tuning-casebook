# 01 Function on a column in the WHERE clause

**Symptom.** A monthly revenue report reads the whole date index even though `orders(order_date)` is indexed.

**What the plan shows** (`results/plans/01-sargable-date.slow.txt`): an index scan over all 300,000 entries, then the filter. `YEAR(order_date) = 2025 AND MONTH(order_date) = 3` has to be evaluated per row, so the index order is no use.

**Fix.** Compare the bare column to a half-open range: `order_date >= '2025-03-01' AND order_date < '2025-04-01'`. The plan becomes an index seek over one month. Half-open (`<` the first day of the next month) also avoids the usual mistake with `BETWEEN` and `datetime` columns.

**When it is not enough.**
- If the expression cannot be turned into a range (say `LEFT(code, 3) = 'ABC'` on a column you cannot change), add a persisted computed column and index that.
- When the range covers a large share of the table, a scan is the right plan and the rewrite changes little.
