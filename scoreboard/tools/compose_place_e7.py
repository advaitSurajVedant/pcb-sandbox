#!/usr/bin/env python3
"""The e7 runs of place-v1 as run folders (pcb-cead, release e7 step 3, part B). Row source only.

usage: uv run python scoreboard/tools/compose_place_e7.py [--check]     (--check writes nothing and compares bytes)

Rule (runs/referee/e7-rescore/PLAN.md lines 34-35, fixed in pcb-bmpf before any e7 row existed; bead rule R3):
place-v1 gets no fresh run. The e7 run "<id>-e7" of stored run <id> holds, per board of that run,
  - a board with a routed board: the stored row with its tier vector replaced by the one eval.metrics.tiers() gave
    under e7 on the same placed and routed files (scoreboard/tools/tiers_rescore.py, pcb-iy84), evaluator label e7;
  - a board with no routed board (no placement, or P0 failed): the stored row, which is the suite's P0 row (T2 = 0 and
    a T0 failure by the place-v1 rule; eval.metrics never saw it), evaluator label e7.
P0, placer, router, sha256, load and every other field stay the stored row's. No row is routed, placed or scored here
and no row is chosen by its value: the rule names every row.

Witness of a row scored again (bead rule R2): compose_e7.rescored() (table.json row with exit 0, evaluator e7, cap 200,
three sha_ok flags; child tier vector = tiers-full.json), and the child's input and routed sha256 are the stored row's
sha256.placed and sha256.routed.
P0 under e7: eval/placement.py and every eval module it imports are the same blobs at the e7 release commit as at the
p1 release commit (checked with git diff), so the stored P0 result is e7's.
Fields the end-to-end scorer derives from the tier vector (t1_kinds, t3_kinds) are kept only where the e7 tier vector
leaves their inputs as stored (T1 and detail.shorts; detail.error_types); elsewhere they are set to null and listed.

Writes runs/eval/<id>-e7/place-v1/{rows.jsonl, meta.json, summary.json, COMPOSED.json}, per board a link to the stored
run's board folder (placed and routed boards, KiCad DRC JSON, logs: the routing's own), and
runs/referee/e7-step3/place-composed-record.json. Prints one JSON line without any tier value. Exit 1 and nothing
written if a check fails.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]  # the evaluator's code comes from here
ROOT = REPO                                 # run folders (tests move this one only)
sys.path.insert(0, str(REPO))

SUITE = "place-v1"
RELEASE = "e7"
RELEASE_COMMIT = "fdd5eef"
P1_COMMIT = "c7abc45"
N_BOARDS = 34
# stored run id -> (source, rows expected, the re-score's rows_map entry is marked extra)
RUNS = {"grid-place-v1-p1-aa1": ("grid", 34, False), "grid-place-v1-p1-aa2": ("grid", 34, False),
        "grid-place-v1-p1-aa3": ("grid", 34, False), "placement-v4-place-v1-p1": ("placer", 34, False),
        "placement-v4-place-v1-p1-aa2": ("placer", 34, False), "placement-v4-place-v1-p1-aa3": ("placer", 34, False),
        "joint-search-v2-place-v1-p1": ("placer", 34, False), "joint-search-v2-place-v1-p1-rr": ("placer", 8, True)}
ROWS_MAP = "runs/referee/e7-rescore/rows_map.json"
OUT_RECORD = "runs/referee/e7-step3/place-composed-record.json"
RULE = ("place-v1 e7 run <id>-e7 = per board of stored run <id>: with a routed board, the stored row with the tier "
        "vector tiers() gave under e7; with no routed board, the stored P0 row (T2 = 0). No fresh run: "
        "runs/referee/e7-rescore/PLAN.md lines 34-35 (letter A of the pad-model request)")


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_place_e7", Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C7 = _tool("compose_e7")
TIER_KEYS = C7.TIER_KEYS


def composed_id(run: str) -> str:
    return f"{run}-{RELEASE}"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def eval_closure(start: str = "placement") -> list:
    """The eval modules eval/<start>.py imports, directly or through another eval module (file names)."""
    seen, todo = set(), [start]
    while todo:
        m = todo.pop()
        p = REPO / "eval" / f"{m}.py"
        if m in seen or not p.exists():
            continue
        seen.add(m)
        src = p.read_text()
        for names in re.findall(r"^\s*from (?:\.|eval) import ([^\n(]+)", src, re.M):
            todo += [x.strip().split(" as ")[0] for x in names.split(",")]
        todo += re.findall(r"^\s*from (?:\.|eval\.)(\w+) import", src, re.M)
        todo += re.findall(r"^\s*import eval\.(\w+)", src, re.M)
    return sorted(f"eval/{m}.py" for m in seen)


def p0_code_check(problems: list) -> dict:
    files = eval_closure("placement")
    names = C7.git("diff", "--name-only", P1_COMMIT, RELEASE_COMMIT, "--", *files)
    if names is None or names.split() or "eval/placement.py" not in files:
        problems.append(f"P0's code differs between {P1_COMMIT} and {RELEASE_COMMIT}: {names}")
    return {"files": files, "changed_between_p1_and_e7": None if names is None else names.split()}


def compose_row(r: dict, x, has_routed_file: bool):
    """One composed row from stored row r and its witnessed e7 re-score x (None = the board has no re-scored row).
    Returns (row, source, problem); row is None when problem is set."""
    b = r["board"]
    old = r.get("tiers") or {}
    shas = r.get("sha256") or {}
    if x is None:
        if r.get("P0_ok") or shas.get("routed") or has_routed_file:
            return None, None, f"{b} has a routed board or passes P0 but no row scored again"
        row = dict(r) | {"evaluator": RELEASE, "tiers": dict(old) | {"evaluator": RELEASE}}
        return row, {"from": "stored P0 row (no routed board)", "tier_keys_differ": [], "fields_cleared": []}, None
    if (not x.get("ok") or not shas.get("routed") or x.get("input_sha256") != shas.get("placed")
            or x.get("routed_sha256") != shas.get("routed")):
        return None, None, f"{b} has no witnessed {RELEASE} row of the stored row's placed and routed boards"
    new = x["tiers"]
    tiers = dict(new) | {"input": old.get("input"), "routed": old.get("routed")}
    row = dict(r) | {"evaluator": RELEASE, "tiers": tiers}
    od, nd = old.get("detail") or {}, new.get("detail") or {}
    cleared = []
    if r.get("t1_kinds") is not None and (old.get("T1_shorts") != new.get("T1_shorts")
                                          or od.get("shorts") != nd.get("shorts")):
        row["t1_kinds"] = None
        cleared.append("t1_kinds")
    if r.get("t3_kinds") is not None and od.get("error_types") != nd.get("error_types"):
        row["t3_kinds"] = None
        cleared.append("t3_kinds")
    differ = [k for k in TIER_KEYS if old.get(k) != new.get(k)]
    return row, {"from": "stored row scored again", "table": f"{x['out']}/table.json", "tier_keys_differ": differ,
                 "fields_cleared": cleared}, None


def compose(run: str, rows_map: list, p0code: dict, problems: list) -> dict:
    from eval import place_suite
    source_kind, expected, extra = RUNS[run]
    cid, tag = composed_id(run), f"{composed_id(run)}/{SUITE}"
    rd = ROOT / "runs/eval" / run / SUITE
    raw = (rd / "rows.jsonl").read_bytes()
    rows = [json.loads(x) for x in raw.decode().splitlines() if x.strip()]
    meta = json.loads((rd / "meta.json").read_text())
    stored_summary = json.loads((rd / "summary.json").read_text())
    if len(rows) != expected or len({r["board"] for r in rows}) != expected:
        problems.append(f"{tag}: the stored run has {len(rows)} rows, expected {expected}")
    if (meta.get("key") or {}).get("source") != source_kind or (meta.get("key") or {}).get("scorer") != "p1":
        problems.append(f"{tag}: the stored run's key is not a p1 run from {source_kind}")
    ent = [e for e in rows_map if e["run"] == run and e["suite"] == SUITE]
    if len(ent) != 1 or not ent[0]["out"].endswith("-sha") or bool(ent[0].get("extra")) != extra:
        problems.append(f"{tag}: rows_map.json has no single -sha table for {run}")
        ent = ent[:1]
    C7.ROOT = ROOT
    res = C7.rescored(run, SUITE, [dict(e, extra=False) for e in ent], problems)
    if set(res) - {r["board"] for r in rows}:
        problems.append(f"{tag}: a re-scored board is not a board of the stored run")
    out_rows, source, links = [], {}, {}
    for r in rows:
        b = r["board"]
        row, src, problem = compose_row(r, res.get(b), (rd / b / "routed.kicad_pcb").exists())
        if problem:
            problems.append(f"{tag}: {problem}")
            continue
        out_rows.append(row)
        source[b] = src
        if (rd / b).is_dir():
            links[f"runs/eval/{cid}/{SUITE}/{b}"] = f"../../{run}/{SUITE}/{b}"
    new = place_suite.summarize(out_rows) if out_rows else {}
    sdiff = {k: [stored_summary.get(k), v] for k, v in new.items() if stored_summary.get(k) != v}
    again = [b for b, s in source.items() if s["from"] == "stored row scored again"]
    differ = {b: s["tier_keys_differ"] for b, s in source.items() if s["tier_keys_differ"]}
    cleared = {b: s["fields_cleared"] for b, s in source.items() if s["fields_cleared"]}
    composed = {"rule": RULE, "stored_run": f"runs/eval/{run}/{SUITE}", "stored_rows_sha256": sha(raw),
                "rows_scored_again": len(again), "rows_stored_p0_rows": len(source) - len(again),
                "rescore_heads": sorted({str(x.get("head")) for x in res.values()}),
                "tier_vector_differs_from_stored": differ, "fields_cleared": cleared,
                "summary_keys_that_differ_from_stored": sdiff,
                "routed_under": {"scorer": "p1", "evaluator": rows[0].get("evaluator") if rows else None,
                                 "p1_release_commit": P1_COMMIT},
                "p0_code": p0code, "generated_by": "scoreboard/tools/compose_place_e7.py"}
    summary = dict(stored_summary) | new | {"id": cid, "composed": composed}
    if isinstance(stored_summary.get("rows"), list):
        summary["rows"] = out_rows
    text = "".join(json.dumps(r) + "\n" for r in out_rows)
    base = f"runs/eval/{cid}/{SUITE}"
    files = {f"{base}/rows.jsonl": text,
             f"{base}/meta.json": json.dumps(dict(meta) | {"id": cid, "composed": composed}, indent=1) + "\n",
             f"{base}/summary.json": json.dumps(summary, indent=1) + "\n",
             f"{base}/COMPOSED.json": json.dumps({"composed": composed, "rows": source}, indent=1) + "\n"}
    record = {"id": cid, "stored": run, "source": source_kind, "dest": base, "rows": len(out_rows),
              "rows_scored_again": len(again), "rows_stored_p0_rows": len(source) - len(again),
              "rows_sha256": sha(text.encode()), "stored_rows_sha256": sha(raw),
              "tier_vector_differs_from_stored": differ, "fields_cleared": cleared,
              "summary_keys_that_differ_from_stored": sorted(sdiff)}
    return {"id": cid, "files": files, "links": links, "record": record, "rows": len(out_rows)}


def main() -> int:
    check = "--check" in sys.argv[1:]
    rows_map = json.loads((ROOT / ROWS_MAP).read_text())
    problems: list = []
    p0code = p0_code_check(problems)
    parts = [compose(run, rows_map, p0code, problems) for run in RUNS]
    files, links = {}, {}
    for p in parts:
        files |= p["files"]
        links |= p["links"]
    files[OUT_RECORD] = json.dumps({"name": "e7-place-composed", "release_commit": RELEASE_COMMIT, "evaluator": RELEASE,
                                    "scorer": "p1", "rule": RULE, "p0_code": p0code,
                                    "runs": [p["record"] for p in parts]}, indent=1) + "\n"
    short = {"check": check, "runs": {p["id"]: p["rows"] for p in parts}, "links": len(links), "written": 0,
             "rows_scored_again": sum(p["record"]["rows_scored_again"] for p in parts),
             "rows_whose_tier_vector_differs": {p["id"]: len(p["record"]["tier_vector_differs_from_stored"])
                                                for p in parts if p["record"]["tier_vector_differs_from_stored"]},
             "rows_with_a_field_cleared": sum(len(p["record"]["fields_cleared"]) for p in parts),
             "p0_code_files": len(p0code["files"])}
    if check:
        diff = [f for f, text in files.items() if not (ROOT / f).exists() or (ROOT / f).read_text() != text]
        diff += [k for k, tgt in links.items() if not (ROOT / k).is_symlink() or os.readlink(ROOT / k) != tgt]
        short["differs_from_disk"], short["first_differing"] = len(diff), diff[:3]
        problems += [f"{f} differs from the composed bytes" for f in diff]
    elif not problems:
        for f, text in files.items():
            (ROOT / f).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / f).write_text(text)
        for k, tgt in links.items():
            p = ROOT / k
            if p.is_symlink():
                p.unlink()
            p.symlink_to(tgt)
            if not p.is_dir():
                problems.append(f"{k}: the link does not reach the stored board folder")
        short["written"] = len(files)
    short["n_problems"], short["problems"] = len(problems), problems[:10]
    print(json.dumps(short))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
