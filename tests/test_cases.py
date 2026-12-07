def test_query_returns_rows(outcome):
    case, r = outcome
    assert r["slow"]["row_count"] > 0, "an empty result would make the comparison meaningless"


def test_fix_returns_identical_rows(outcome):
    case, r = outcome
    assert r["fast"]["rows"] == r["slow"]["rows"]


def test_fix_reads_fewer_pages(outcome):
    case, r = outcome
    need = case.meta["min_reads_ratio"]
    slow, fast = r["slow"]["logical_reads"], r["fast"]["logical_reads"]
    assert fast * need <= slow, f"{case.slug}: {slow} -> {fast} reads, wanted at least {need}x fewer"
