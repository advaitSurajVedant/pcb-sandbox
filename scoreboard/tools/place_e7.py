"""Shared by the e7 twins of the place-v1 tools (pcb-cead, part B): names, the composed-run witness, text swaps.

No arithmetic lives here: the twins load noise_place_p1.py, gain_place_p1.py and joint_search_v2_p1_report.py as
private copies and change the row source and the release label only (bead rule R1).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITE = "place-v1"
RELEASE = "e7"
RELEASE_COMMIT = "fdd5eef"
P1_COMMIT = "c7abc45"
RECORD = "runs/referee/e7-step3/place-composed-record.json"
NOISE = "scoreboard/noise/e7-place-v1.json"
BAR = "scoreboard/baselines/grid-e7-place-v1.json"
NOISE_REPORT = "scoreboard/reports/2026-10-11-place-v1-e7-noise"
P1_NOISE = "scoreboard/noise/p1-place-v1.json"
P1_BAR = "scoreboard/baselines/grid-p1-place-v1.json"
P1_NOISE_REPORT = "scoreboard/reports/2026-10-10-place-v1-p1-noise"
REQUEST = "comms/rfc/2026-10-11-pad-model-drill-offset.md"
REQUEST_NAMED = ["PWRmeter_PWMeter"]  # the place-v1 board the pad-model request named
ROW_SOURCE = ("Rows: the stored p1 runs' placed and routed boards scored again under e7 (pcb-iy84), composed into run "
              "folders runs/eval/<stored id>-e7 by scoreboard/tools/compose_place_e7.py; nothing was routed or placed "
              "again (letter A of the pad-model request; runs/referee/e7-rescore/PLAN.md lines 34-35). A board with no "
              "routed board keeps the suite's P0 row (T2 = 0).")
CHECKS_REPLACED = [
    "summary.json = summarize(rows): the composer writes the summary from the composed rows, so the check cannot fail; "
    "in its place the composer compares the e7 summary with the stored run's summary.json and lists the keys that "
    "differ (place-composed-record.json: summary_keys_that_differ_from_stored)",
    "the rows' evaluator label: written by the composer; the witness is each row's table.json row (exit 0, evaluator "
    "e7, cap 200, three sha_ok flags), its child tier vector equal to tiers-full.json, and the child's input and "
    "routed sha256 equal to the stored row's sha256.placed and sha256.routed",
    "P0 under e7: not computed again; eval/placement.py and the eval modules it imports are the same blobs at "
    f"{RELEASE_COMMIT} as at {P1_COMMIT} (git diff, checked by the composer)",
    "KiCad DRC JSON (routed_drc.json, p0_drc.json): the routing-time reports of the same board files, reached through "
    "the composed folders' links; the re-score kept no DRC JSON (E0 is met for the tier vector only: pcb-37dp)",
    "the wave recorder's loads, marks and wall times, cpus and jobs: the stored runs' (no routing under e7)",
    "t1_kinds and t3_kinds of a row: the stored values, kept only where the e7 tier vector leaves T1, detail.shorts "
    "and detail.error_types as stored (the composer sets them to null elsewhere and lists the rows)",
]


def cid(run: str) -> str:
    return f"{run}-{RELEASE}"


def tool(name: str, tag: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_{tag}", Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def swap(text: str, old: str, new: str) -> str:
    """Replace a label that must stand in the old tool's text exactly once (a changed old tool stops the twin)."""
    if text.count(old) != 1:
        raise ValueError(f"label not found exactly once ({text.count(old)}): {old[:60]!r}")
    return text.replace(old, new)


def record(run_ids: list, problems: list, root: Path | None = None, path: str = RECORD) -> dict:
    """The composer's record of the named e7 runs; a rows file that is not the composer's bytes is a problem."""
    root = root or ROOT
    try:
        by = {r["id"]: r for r in json.loads((root / path).read_text())["runs"]}
    except (OSError, ValueError, KeyError) as e:
        problems.append(f"{path}: {e}")
        return {}
    for c in run_ids:
        p = root / "runs/eval" / c / SUITE / "rows.jsonl"
        if c not in by or not p.exists() or sha(p.read_bytes()) != by[c]["rows_sha256"]:
            problems.append(f"{c}: rows.jsonl is not the composed file of {path}")
    return {c: by[c] for c in run_ids if c in by}


def e6_to_e7(rec: dict) -> dict:
    """Per e7 run: rows, rows scored again, and the boards whose tier vector differs from the stored e6 row."""
    runs = {c: {"rows": r["rows"], "scored_again": r["rows_scored_again"],
                "tier_vector_differs": r["tier_vector_differs_from_stored"],
                "summary_keys_that_differ": r["summary_keys_that_differ_from_stored"]} for c, r in rec.items()}
    boards = sorted({b for r in runs.values() for b in r["tier_vector_differs"]})
    return {"runs": runs, "boards_that_differ": boards, "request": REQUEST, "request_named": REQUEST_NAMED,
            "differ_and_not_named_by_the_request": [b for b in boards if b not in REQUEST_NAMED],
            "keys_compared": "T0..T5 (wl ratio, vias, runtime), clean_pass, flags"}


def rules_section(md: str, mark: str = "<!-- results below") -> str:
    return md[md.index("## RULES"):md.index(mark)]


def rules_copied(e7_md: Path, p1_md: Path) -> bool:
    """The e7 report's RULES section is the p1 report's, byte for byte."""
    try:
        return rules_section(e7_md.read_text()) == rules_section(p1_md.read_text())
    except (OSError, ValueError):
        return False
