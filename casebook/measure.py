"""Measure every case before and after its fix and write results/.

    python -m casebook.measure           # needs a running SQL Server, see README
"""
import json
import sys

from . import db
from .cases import discover
from .planfmt import format_plans


def run_case(conn, case, runs=3, with_plans=False):
    """Slow state, measure, fix, measure. `undo.sql` always restores the baseline,
    so one case's indexes and procedures never change another case's plans."""
    db.run_script(conn, case.read("undo"))
    try:
        db.run_script(conn, case.read("before"))
        slow = db.measure(conn, case.slow, runs)
        plans = {}
        if with_plans:
            plans["slow"] = format_plans(db.actual_plans(conn, case.plan_script("slow")))
        db.run_script(conn, case.read("after"))
        fast = db.measure(conn, case.fast, runs)
        if with_plans:
            plans["fast"] = format_plans(db.actual_plans(conn, case.plan_script("fast")))
    finally:
        db.run_script(conn, case.read("undo"))
    return {"slow": slow, "fast": fast, "plans": plans}


def _table(results, version):
    lines = [f"Measured on {version}.", "",
             "| Case | Logical reads before | after | Reduction | Elapsed before (ms) | after (ms) |",
             "|---|---:|---:|---:|---:|---:|"]
    for slug, title, r in results:
        s, f = r["slow"], r["fast"]
        lines.append(f"| {slug}: {title} | {s['logical_reads']:,} | {f['logical_reads']:,} "
                     f"| {s['logical_reads'] / max(f['logical_reads'], 1):,.0f}x "
                     f"| {s['elapsed_ms']:,} | {f['elapsed_ms']:,} |")
    return "\n".join(lines)


def main():
    reuse = "--reuse" in sys.argv
    db.wait_for_server()
    conn = db.connect(db.DB_NAME) if reuse else db.build_database()
    version = db.server_version(conn)
    out_dir = db.ROOT / "results"
    (out_dir / "plans").mkdir(parents=True, exist_ok=True)
    results = []
    for case in discover():
        r = run_case(conn, case, with_plans=True)
        for which in ("slow", "fast"):
            (out_dir / "plans" / f"{case.slug}.{which}.txt").write_text(r["plans"][which], encoding="utf-8")
        for which in ("slow", "fast"):
            r[which].pop("rows")
        r.pop("plans")
        results.append((case.slug, case.meta["title"], r))
        print(f"{case.slug}: {r['slow']['logical_reads']:,} -> {r['fast']['logical_reads']:,} reads", flush=True)
    (out_dir / "measurements.json").write_text(json.dumps(
        {"server": version, "cases": {s: r for s, _, r in results}}, indent=2), encoding="utf-8")
    (out_dir / "RESULTS.md").write_text(_table(results, version) + "\n", encoding="utf-8")
    print(_table(results, version))


if __name__ == "__main__":
    main()
