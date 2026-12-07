"""The generator must be deterministic: these totals are fixed by the arithmetic
in sql/01_generate.sql, so any drift means the data (and every measurement) changed."""
from decimal import Decimal

from casebook import db


def one(conn, sql):
    return db.run_batch(conn, sql)[0]


def test_row_counts_and_totals(conn):
    assert one(conn, "SELECT COUNT(*), SUM(total_amount), SUM(CAST(customer_id AS BIGINT)) FROM dbo.orders") \
        == (300000, Decimal("753012924.56"), 2249927271)
    assert one(conn, "SELECT COUNT(*), SUM(amount_due), SUM(amount_paid), "
                     "SUM(CASE WHEN status = 'OPEN' THEN 1 ELSE 0 END) FROM dbo.invoices") \
        == (250000, Decimal("627509410.40"), Decimal("571420381.67"), 20000)
    assert one(conn, "SELECT COUNT(*), SUM(CAST(qty AS BIGINT)), SUM(CAST(product_id AS BIGINT)) "
                     "FROM dbo.stock_moves") == (500000, 12450408, 500254576)
    assert one(conn, "SELECT COUNT(*), SUM(unit_price) FROM dbo.products") == (2000, Decimal("2001939.50"))
    assert one(conn, "SELECT COUNT(*) FROM dbo.customers")[0] == 20000


def test_skew_that_case_5_depends_on(conn):
    assert one(conn, "SELECT COUNT(*) FROM dbo.orders WHERE customer_id = 1")[0] == 75012
    assert one(conn, "SELECT COUNT(*) FROM dbo.orders WHERE customer_id = 12345")[0] < 50


def test_diagnostics_script_runs(conn):
    from casebook.db import ROOT
    db.run_script(conn, (ROOT / "diagnostics.sql").read_text(encoding="utf-8"))
