import json
from dataclasses import dataclass
from pathlib import Path

from .db import ROOT

CASES_DIR = ROOT / "cases"


@dataclass
class Case:
    slug: str
    dir: Path
    meta: dict

    def read(self, name):
        p = self.dir / f"{name}.sql"
        return p.read_text(encoding="utf-8") if p.exists() else ""

    @property
    def slow(self):
        return self.read("slow")

    @property
    def fast(self):
        # A fix that only adds an index or edits an object keeps the query text.
        return self.read("fast") or self.read("slow")

    def plan_script(self, which):
        return self.read(f"plan_{which}") or getattr(self, which)


def discover():
    return [Case(p.name, p, json.loads((p / "case.json").read_text(encoding="utf-8")))
            for p in sorted(CASES_DIR.iterdir()) if (p / "case.json").exists()]
