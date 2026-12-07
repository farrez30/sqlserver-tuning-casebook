import os

import pytest

from casebook import db
from casebook.cases import discover


@pytest.fixture(scope="session")
def conn():
    db.wait_for_server()
    c = db.connect(db.DB_NAME) if os.environ.get("CASEBOOK_REUSE_DB") else db.build_database()
    yield c
    c.close()


CASES = discover()


@pytest.fixture(scope="module", params=CASES, ids=[c.slug for c in CASES])
def outcome(request, conn):
    """Run one case: slow state, measure, apply the fix, measure again."""
    from casebook.measure import run_case
    case = request.param
    return case, run_case(conn, case, runs=1)
