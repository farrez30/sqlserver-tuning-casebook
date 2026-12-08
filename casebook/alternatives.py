"""Measure the alternatives the case notes mention, against the same slow query.

    python -m casebook.alternatives [--reuse]
"""
import sys

from . import db
from .cases import discover

PROC_HEAD = "CREATE OR ALTER PROCEDURE dbo.usp_order_summary @customer_id INT AS BEGIN SET NOCOUNT ON; "
PROC_BODY = ("SELECT status, COUNT(*) AS orders_count, SUM(total_amount) AS revenue FROM dbo.orders "
             "WHERE customer_id = @customer_id GROUP BY status ORDER BY status")

# slug, name, setup, undo, query script (None = the case's slow.sql)
ALTERNATIVES = [
    ("04-covering-index", "filtered index on due_date WHERE status = 'OPEN'",
     "CREATE INDEX ix_invoices_open_filtered ON dbo.invoices (due_date) "
     "INCLUDE (customer_id, amount_due, amount_paid) WHERE status = 'OPEN';",
     "DROP INDEX IF EXISTS ix_invoices_open_filtered ON dbo.invoices;", None),
    ("05-parameter-sniffing", "covering index on (customer_id) INCLUDE (status, total_amount)",
     "CREATE INDEX ix_orders_customer_cov ON dbo.orders (customer_id) INCLUDE (status, total_amount);",
     "DROP INDEX IF EXISTS ix_orders_customer_cov ON dbo.orders;", None),
    ("05-parameter-sniffing", "OPTIMIZE FOR UNKNOWN",
     PROC_HEAD + PROC_BODY + " OPTION (OPTIMIZE FOR UNKNOWN); END", "", None),
    ("06-scalar-udf", "same scalar function with inlining allowed (SQL Server 2019+ default)",
     "CREATE OR ALTER FUNCTION dbo.fn_open_balance (@customer_id INT) RETURNS DECIMAL(14,2) AS BEGIN "
     "DECLARE @b DECIMAL(14,2); SELECT @b = SUM(amount_due - amount_paid) FROM dbo.invoices "
     "WHERE customer_id = @customer_id AND status = 'OPEN'; RETURN ISNULL(@b, 0); END", "", None),
    ("06-scalar-udf", "inline table-valued function with CROSS APPLY",
     "CREATE OR ALTER FUNCTION dbo.fn_open_balance_tvf (@customer_id INT) RETURNS TABLE AS RETURN "
     "(SELECT ISNULL(SUM(amount_due - amount_paid), 0) AS balance FROM dbo.invoices "
     "WHERE customer_id = @customer_id AND status = 'OPEN');",
     "DROP FUNCTION IF EXISTS dbo.fn_open_balance_tvf;",
     "SET NOCOUNT ON; SELECT c.customer_id, b.balance AS open_balance FROM dbo.customers c "
     "CROSS APPLY dbo.fn_open_balance_tvf(c.customer_id) b ORDER BY c.customer_id;"),
]


def run_alternative(conn, case, setup, undo, script, runs=1):
    """Return (slow, alt) measurements; the case is always restored afterwards."""
    db.run_script(conn, case.read("undo"))
    try:
        db.run_script(conn, case.read("before"))
        slow = db.measure(conn, case.slow, runs)
        db.run_script(conn, setup)
        alt = db.measure(conn, script or case.slow, runs)
    finally:
        db.run_script(conn, undo)
        db.run_script(conn, case.read("undo"))
    return slow, alt


def main():
    db.wait_for_server()
    conn = db.connect(db.DB_NAME) if "--reuse" in sys.argv else db.build_database()
    cases = {c.slug: c for c in discover()}
    lines = ["| Case | Alternative | Logical reads | Elapsed (ms) |", "|---|---|---:|---:|"]
    for slug, name, setup, undo, script in ALTERNATIVES:
        slow, alt = run_alternative(conn, cases[slug], setup, undo, script, runs=3)
        assert alt["rows"] == slow["rows"], f"{slug}: {name} returns different rows"
        lines.append(f"| {slug} | {name} | {alt['logical_reads']:,} | {alt['elapsed_ms']:,} |")
        print(lines[-1], flush=True)
    (db.ROOT / "results" / "alternatives.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
