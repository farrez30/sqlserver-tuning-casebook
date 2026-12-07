"""Connection, script execution and measurement helpers (pymssql only)."""
import os
import re
import statistics
import time
from pathlib import Path

import pymssql

ROOT = Path(__file__).resolve().parent.parent
DB_NAME = "casebook"
MARKER = "-- MEASURE"

HOST = os.environ.get("CASEBOOK_HOST", "localhost")
PORT = int(os.environ.get("CASEBOOK_PORT", "1433"))
USER = os.environ.get("CASEBOOK_USER", "sa")
PASSWORD = os.environ.get("CASEBOOK_PASSWORD", "Casebook_Passw0rd!")


def connect(database="master"):
    return pymssql.connect(server=HOST, port=PORT, user=USER, password=PASSWORD,
                           database=database, autocommit=True,
                           login_timeout=15, timeout=900)


def wait_for_server(seconds=180):
    deadline = time.time() + seconds
    while True:
        try:
            connect().close()
            return
        except Exception:
            if time.time() > deadline:
                raise
            time.sleep(2)


def batches(sql):
    """Split a script on GO lines, the way sqlcmd does."""
    return [b for b in re.split(r"^\s*GO\s*$", sql, flags=re.M | re.I) if b.strip()]


def run_batch(conn, sql):
    """Run one batch and return the rows of its last result set."""
    cur = conn.cursor()
    cur.execute(sql)
    rows = []
    while True:
        if cur.description:
            rows = cur.fetchall()
        if not cur.nextset():
            break
    return rows


def run_script(conn, sql):
    for b in batches(sql):
        run_batch(conn, b)


def build_database():
    """Drop and recreate the casebook database from the files in sql/."""
    with connect() as master:
        run_batch(master, f"IF DB_ID('{DB_NAME}') IS NOT NULL BEGIN "
                          f"ALTER DATABASE {DB_NAME} SET SINGLE_USER WITH ROLLBACK IMMEDIATE; "
                          f"DROP DATABASE {DB_NAME}; END")
        run_batch(master, f"CREATE DATABASE {DB_NAME}")
    conn = connect(DB_NAME)
    for path in sorted((ROOT / "sql").glob("*.sql")):
        run_script(conn, path.read_text(encoding="utf-8"))
    return conn


def server_version(conn):
    return run_batch(conn, "SELECT @@VERSION")[0][0].splitlines()[0]


def _session_counters(conn):
    reads, cpu = run_batch(
        conn, "SELECT logical_reads, cpu_time FROM sys.dm_exec_sessions WHERE session_id = @@SPID")[0]
    return reads, cpu


def measure(conn, script, runs=3):
    """Execute a script `runs` times; report logical reads, CPU and elapsed time.

    Everything before a `-- MEASURE` line is warm-up and not counted. Reads come
    from the session counter, so they include reads done inside functions,
    cursors and temp tables, which a per-statement plan would not show.
    """
    warm, _, main = script.partition(MARKER) if MARKER in script else ("", "", script)
    reads, cpus, times, rows = [], [], [], []
    for _ in range(runs):
        if warm.strip():
            run_batch(conn, warm)
        r0, c0 = _session_counters(conn)
        t0 = time.perf_counter()
        rows = run_batch(conn, main)
        elapsed = (time.perf_counter() - t0) * 1000
        r1, c1 = _session_counters(conn)
        reads.append(r1 - r0)
        cpus.append(c1 - c0)
        times.append(elapsed)
    return {"rows": rows, "row_count": len(rows),
            "logical_reads": int(statistics.median(reads)),
            "cpu_ms": int(statistics.median(cpus)),
            "elapsed_ms": int(statistics.median(times))}


def actual_plans(conn, script):
    """Run a script once with STATISTICS XML on; return the plan XML strings."""
    warm, _, main = script.partition(MARKER) if MARKER in script else ("", "", script)
    if warm.strip():
        run_batch(conn, warm)
    cur = conn.cursor()
    cur.execute("SET STATISTICS XML ON")
    plans = []
    cur.execute(main)
    while True:
        if cur.description:
            for row in cur.fetchall():
                if row and isinstance(row[0], str) and row[0].startswith("<ShowPlanXML"):
                    plans.append(row[0])
        if not cur.nextset():
            break
    cur.execute("SET STATISTICS XML OFF")
    return plans
