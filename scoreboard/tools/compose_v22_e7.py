#!/usr/bin/env python3
"""fr-keepout@v22's first run under e7 as a run folder (pcb-fq8p). Row source only; prints no tier value.

usage: uv run python scoreboard/tools/compose_v22_e7.py [--check]      (--check writes nothing and compares bytes)

Rule (bead pcb-fq8p, note "THE SPEC UNDER e7" item 1; fixed in pcb-bmpf before any e7 row existed:
runs/referee/e7-rescore/PLAN.md lines 30-31; names in runs/referee/e7-fresh/numbering.json, key "v22"):
  dev-v2  the rows of the fresh run fr-keepout@v22-e7-fresh on the 2 boards of numbering "two" + on each of the other
          54 boards the row of the stored run fr-keepout@v22-e6 scored again under e7.
  dev-v1  the 97 rows of the stored run scored again under e7.
The second rows of the 6 treated boards are the fresh run fr-keepout@v22-e7-rr's own (a board-subset run folder made
under e7; nothing is composed for it). The verdict tool reads both; this tool reads no tier to choose a row.

A twin of scoreboard/tools/compose_e7.py: that module's code runs unchanged with the names below (version, router
commit, run list, records). Writes runs/eval/fr-keepout@v22-e7-c1/{dev-v2,dev}/ and
runs/referee/fr-keepout-v22-e7/composed-record.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compose_e7 as M  # noqa: E402

VERSION = "fr-keepout@v22"
NAMES = {
    "CHAMPION": VERSION,  # compose_e7's name for "the version whose rows are composed"
    "ROUTER_COMMIT": "5a50705",
    "RUNS": (1,),
    "STORED_RECORD": "runs/referee/fr-keepout-v22-e6/job1-record.json",
    "OUT_RECORD": "runs/referee/fr-keepout-v22-e7/composed-record.json",
    "RECORD_NAME": "e7-composed-v22",
    "GENERATED_BY": "scoreboard/tools/compose_v22_e7.py (composition: scoreboard/tools/compose_e7.py)",
    "RULE": ("the fresh run's rows on the 2 boards of numbering.json 'two' (dev-v2 only) + the stored run's other "
             "rows scored again under e7; bead pcb-fq8p item 1, PLAN.md lines 30-31 of runs/referee/e7-rescore"),
}


def numbering_v22(numbering: dict) -> dict:
    """numbering.json as compose_e7 reads it, with v22's one composed run in place of v21's three."""
    v = numbering["v22"]
    return dict(numbering) | {"composed": {"1": {"stored": v["stored"], "fresh": v["fresh_two"]}}}


def apply() -> None:
    for k, v in NAMES.items():
        assert hasattr(M, k), k
        setattr(M, k, v)
    base = M.load_numbering
    if getattr(base, "__name__", "") != "load_v22":
        def load_v22() -> dict:
            return numbering_v22(base())
        M.load_numbering = load_v22


def main() -> int:
    apply()
    return M.main()


if __name__ == "__main__":
    sys.exit(main())
