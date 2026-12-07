# 03 Cursor loop building a running total

**Symptom.** A stock ledger for the first 100 SKUs (about 25,000 moves) takes about 0.7 seconds here, and the time grows with the number of rows.

**What happens.** The cursor fetches one row, updates a variable, inserts one row into a temp table, and repeats. Each pass costs a fetch, an insert and a trip through the executor. The session counter shows 76,604 logical reads for 25,000 rows. That count includes the temp-table work, which a plan for the cursor query does not show.

**Fix.** One statement: `SUM(qty) OVER (PARTITION BY product_id ORDER BY move_id ROWS UNBOUNDED PRECEDING)`. The index on `(product_id) INCLUDE (qty)` already provides everything the query needs, so it reads that index once.

**Details worth knowing.**
- Write the frame as `ROWS`. The default frame with an `ORDER BY` is `RANGE`, which treats ties as peers and is slower. Here `move_id` is unique so both give the same numbers, but `ROWS` skips the extra work.
- `qty` is cast to `BIGINT` before summing so a long ledger cannot overflow `INT`. The cursor version uses a `BIGINT` variable for the same reason.
- The test compares all 25,000 rows, not a total, so a wrong reset at a product boundary would fail it.
