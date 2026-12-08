"""The alternatives named in the case notes: same rows, and the reads the notes claim."""
import pytest

from casebook.alternatives import ALTERNATIVES, run_alternative
from casebook.cases import discover

CASES = {c.slug: c for c in discover()}


@pytest.fixture(scope="module", params=ALTERNATIVES, ids=[a[1][:40] for a in ALTERNATIVES])
def measured(request, conn):
    slug, name, setup, undo, script = request.param
    slow, alt = run_alternative(conn, CASES[slug], setup, undo, script)
    return name, slow, alt


def test_same_rows_as_the_slow_query(measured):
    _, slow, alt = measured
    assert alt["rows"] == slow["rows"]


def test_reads_match_what_the_notes_say(measured):
    name, slow, alt = measured
    if name.startswith("OPTIMIZE FOR UNKNOWN"):
        assert alt["logical_reads"] * 2 > slow["logical_reads"]      # no real help
    elif name.startswith("same scalar function"):
        assert alt["logical_reads"] > 100_000                         # inlining alone is not enough
    else:
        assert alt["logical_reads"] * 10 < slow["logical_reads"]
