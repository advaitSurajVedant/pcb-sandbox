"""Release material of the placement suite place-v1 (docs/PCB_END_TO_END.md section 4; bead pcb-6wn step 2),
released with placement scorer p1 (eval/PROTOCOL.md section 11): a changed suite file or copy is a new release.

    uv run python -m eval.make_place_v1            writes eval/place_v1_make_input.py and eval/suites/place-v1.json
    uv run python -m eval.make_place_v1 --check    exit 1 when a rebuild would change either file (writes nothing)

Routes nothing. Inputs, all read only:
  router/place/make_input.py at SOURCE_COMMIT (git show)  -> the frozen copy, the commit and sha256 in its header
  data/manifests/place-v1.json and place-v1.SHA256SUMS    -> the boards and their 5 file hashes (the builder's files)
  runs/eval/<REFERENCE_RUN>/place-v1/                     -> the reference placements routed by the pin and scored:
      rows.jsonl decides kept and dropped (KEEP_RULE); <board>/p0_drc.json gives input_t3 (INPUT_T3)
The build fails closed: a board file or a scored board whose sha256 is not SHA256SUMS', or a reference run with
another pin, stops it. Prints one JSON line; per-board details and the comparison with the builder's T3 split
(runs/builder/place-t3-split, informational, not part of the suite file) go to
runs/referee/place_v1_release/crosscheck.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

from . import drc, e2e_kinds

ROOT = Path(__file__).resolve().parent.parent
NAME = "place-v1"
SOURCE = "router/place/make_input.py"
SOURCE_COMMIT = "4e8428fff68d6096896ed0fce93cd8f1cb537dfa"  # the last commit that changed SOURCE
SOURCE_SHA256 = "6c5e7f8af13d78dc7a3a3595493a49d610cc84da8ecbce86ad1bac2f3926f073"
COPY = ROOT / "eval" / "place_v1_make_input.py"
MARK = "# ---- frozen source below this line ----\n"
SUITE = ROOT / "eval" / "suites" / "place-v1.json"
MANIFEST = ROOT / "data" / "manifests" / "place-v1.json"
SUMS = ROOT / "data" / "manifests" / "place-v1.SHA256SUMS"
BOARDS = ROOT / "data" / "boards" / "placement"
FILES = ("input.kicad_pcb", "input.kicad_pro", "reference.kicad_pcb", "reference.kicad_pro", "fixed.json")
PIN = {"name": "fr-keepout v21", "commit": "f5d8428", "eval_commit": "cce1b7c", "budget_s": 300.0, "seed": 0}
REFERENCE_RUN = "place-v1-reference-v21-e6"
REPORT = "scoreboard/reports/2026-10-10-place-v1-reference-v21-e6.md"
BUILDER_SPLIT = ROOT / "runs" / "builder" / "place-t3-split" / "summary.json"
DETAILS = ROOT / "runs" / "referee" / "place_v1_release" / "crosscheck.json"
PART_CLASSES = ("one_part", "fixed_parts", "with_free", "other")
KEEP_RULE = ("A board stays when its reference placement passes P0 and the pinned router gives T0 ok, T1 = 0 and "
             "T2 = 1 on it. A board that fails is run once more: failing both runs drops it, passing one of the two "
             "keeps it and lists it under one_of_two.")
INPUT_T3 = ("input_t3 = the error items of KiCad's DRC on the placed, unrouted reference board (p0_drc.json of the "
            "reference run): n, by kind, and by the parts an item touches: one_part (inside one footprint), "
            "fixed_parts (two or more footprints, all fixed), with_free (two or more footprints, at least one free: "
            "another placement can clear it), other (an item that is not a pad or a footprint). The P0 DRC runs "
            "with the board's own severities and only courtyards_overlap forced to error; the T3 tier uses "
            "eval.metrics.POLICY.")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def copy_bytes() -> bytes:
    """The frozen copy: a comment header, then SOURCE at SOURCE_COMMIT byte for byte."""
    src = subprocess.run(["git", "-C", str(ROOT), "show", f"{SOURCE_COMMIT}:{SOURCE}"], capture_output=True,
                         check=True).stdout
    if sha(src) != SOURCE_SHA256:
        raise ValueError(f"{SOURCE} at {SOURCE_COMMIT[:7]} has sha256 {sha(src)}, not SOURCE_SHA256")
    head = (f"# FROZEN COPY of the input conversion of the placement suite {NAME} (eval/suites/{NAME}.json).\n"
            f"# Source: {SOURCE} at commit {SOURCE_COMMIT}\n"
            f"# Source sha256: {SOURCE_SHA256}\n"
            "# Written by eval/make_place_v1.py, never edited by hand: below the marker line this file is the source,\n"
            "# byte for byte (eval/tests/test_place_v1.py checks the hash). A changed conversion is a new suite release.\n"
            "# CLI of the copy: python3 -m eval.place_v1_make_input <unrouted.kicad_pcb> <out_dir>\n")
    return head.encode() + MARK.encode() + src


def read_sums(path: Path = SUMS) -> dict[str, dict[str, str]]:
    """{board id: {file name: sha256}} from the builder's SHA256SUMS; every board lists exactly FILES."""
    out: dict[str, dict[str, str]] = {}
    for ln in path.read_text().splitlines():
        if ln.strip():
            h, name = ln.split(None, 1)
            bid, fname = name.strip().rsplit("/", 1)
            out.setdefault(bid, {})[fname] = h
    bad = sorted(b for b, f in out.items() if set(f) != set(FILES))
    if bad:
        raise ValueError(f"{path.name}: boards without exactly the {len(FILES)} files: {bad[:5]}")
    return out


def input_t3(report: dict, items: dict, free: set[str]) -> dict:
    """INPUT_T3 of one KiCad DRC report. items = eval.e2e_kinds.board_items of the same board; free = the uuids of
    its free footprints. Excluded items and warnings are not counted (as eval.drc.summarize's errors)."""
    kinds: Counter = Counter()
    parts: Counter = Counter()
    for v in report.get("violations") or []:
        if v.get("severity") != "error" or v.get("excluded"):
            continue
        kinds[v.get("type", "?")] += 1
        ks = [items["kinds"].get(str(i.get("uuid"))) for i in v.get("items") or []]
        fps = {k[1] for k in ks if k is not None and k[1] is not None}
        if not ks or any(k is None or k[1] is None for k in ks):
            parts["other"] += 1
        elif len(fps) == 1:
            parts["one_part"] += 1
        elif fps & free:
            parts["with_free"] += 1
        else:
            parts["fixed_parts"] += 1
    return {"n": sum(kinds.values()), "kinds": dict(sorted(kinds.items())),
            "parts": {k: parts.get(k, 0) for k in PART_CLASSES}}


def passes(row: dict) -> bool:
    t = row["tiers"]
    return bool(row["P0_ok"] and t["T0_integrity_ok"] is True and t["T1_shorts"] == 0
                and t["T2_legal_completion"] == 1.0 and "error" not in (t.get("flags") or []))


def failed_tier(row: dict) -> str:
    t = row["tiers"]
    if "error" in (t.get("flags") or []):
        return "error row"
    for name, ok in (("P0", row["P0_ok"]), ("T0", t["T0_integrity_ok"] is True), ("T1", t["T1_shorts"] == 0),
                     ("T2", t["T2_legal_completion"] == 1.0)):
        if not ok:
            return name
    return "none"


def _rows(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text().splitlines() if ln.strip()] if path.is_file() else []


def build(copy_sha: str) -> tuple[dict, list[dict]]:
    """(the suite file's content, per-board details for the cross-check file)."""
    man = json.loads(MANIFEST.read_text())
    sums = read_sums()
    run_dir = ROOT / "runs" / "eval" / REFERENCE_RUN / NAME
    ran = json.loads((run_dir / "meta.json").read_text())["key"]["inner_router"]
    keys = ("commit", "eval_commit", "budget_s", "seed")
    if [ran[k] for k in keys] != [PIN[k] for k in keys]:
        raise ValueError(f"{REFERENCE_RUN} ran with another pin: {ran}")
    rows = {r["board"]: r for r in _rows(run_dir / "rows.jsonl")}
    if sorted(rows) != sorted(man["ids"]) or sorted(sums) != sorted(man["ids"]):
        raise ValueError("the manifest, SHA256SUMS and the reference run do not name the same boards")
    if not (ROOT / REPORT).is_file():
        raise ValueError(f"{REPORT} is missing")
    again_id = f"{REFERENCE_RUN}-rr"
    again = {r["board"]: r for r in _rows(ROOT / "runs" / "eval" / again_id / NAME / "rows.jsonl")}
    builder = json.loads(BUILDER_SPLIT.read_text()).get("never_clean") if BUILDER_SPLIT.is_file() else None
    info = {b["id"]: b for b in man["boards"]}
    boards, dropped, one_of_two, details = [], [], [], []
    for bid in man["ids"]:
        d, row = BOARDS / bid, rows[bid]
        hashes = {f: sums[bid][f] for f in FILES}
        wrong = [f for f in FILES if not (d / f).is_file() or sha((d / f).read_bytes()) != hashes[f]]
        scored = row["sha256"]
        if wrong or scored["placed"] != hashes["reference.kicad_pcb"] or scored["input"] != hashes["input.kicad_pcb"]:
            raise ValueError(f"{bid}: board files {wrong} or the boards the reference run scored are not SHA256SUMS'")
        report = json.loads((run_dir / bid / "p0_drc.json").read_text())
        items = e2e_kinds.parse(d / "reference.kicad_pcb")
        fixed = json.loads((d / "fixed.json").read_text())
        t3 = input_t3(report, items, e2e_kinds.free_of(items, {f["uuid"] for f in fixed["fixed"]}))
        counts = drc.summarize(report)
        if counts["errors"] != t3["n"]:
            raise ValueError(f"{bid}: input_t3 {t3['n']} is not eval.drc.summarize's errors {counts['errors']}")
        rec = {"id": bid, **{k: info[bid].get(k) for k in ("repository", "footprints", "free", "fixed",
                                                         "copper_layers")}, "sha256": hashes, "input_t3": t3}
        runs = [(REFERENCE_RUN, row)] + ([(again_id, again[bid])] if bid in again else [])
        fails = [name for name, r in runs if not passes(r)]
        kept = len(fails) < len(runs)
        if kept:
            boards.append(rec)
            if fails:
                one_of_two.append(bid)
        else:
            tier = failed_tier(row)
            dropped.append({**rec, "tier": tier, "report": REPORT,
                            "reason": f"the keep rule fails at {tier} in {len(fails)} of {len(runs)} runs of the "
                                      "pinned router on the reference placement",
                            "runs": [{"run": name, "T2": r["tiers"]["T2_legal_completion"],
                                      "required": (r["tiers"].get("detail") or {}).get("required"),
                                      "unconnected_legal": (r["tiers"].get("detail") or {}).get("unconnected_legal")}
                                     for name, r in runs]})
        types = (row["tiers"].get("detail") or {}).get("error_types") or {}
        details.append({"board": bid, "kept": kept, "footprints": info[bid].get("footprints"),
                        "T3": row["tiers"]["T3_drc_errors"], "input_t3": t3, "tier_error_types": types,
                        "tier_minus_input": {k: types.get(k, 0) - t3["kinds"].get(k, 0)
                                             for k in sorted(set(types) | set(t3["kinds"]))
                                             if types.get(k, 0) != t3["kinds"].get(k, 0)},
                        "excluded_items": counts["excluded"],
                        "builder_never_clean": (builder or {}).get(bid) if builder is not None else "no file"})
    suite = {
        "name": NAME,
        "kind": "placement suite (docs/PCB_END_TO_END.md section 4); built by eval/make_place_v1.py",
        "boards_root": rel(BOARDS),
        "files": list(FILES),
        "source_manifest": {"path": rel(MANIFEST), "sha256": sha(MANIFEST.read_bytes())},
        "hashes": {"path": rel(SUMS), "sha256": sha(SUMS.read_bytes())},
        "conversion": {"frozen_copy": rel(COPY), "frozen_copy_sha256": copy_sha, "source": SOURCE,
                       "source_commit": SOURCE_COMMIT, "source_sha256": SOURCE_SHA256},
        "inner_router": dict(PIN),
        "reference_run": {"id": REFERENCE_RUN, "rows": rel(run_dir / "rows.jsonl"),
                          "rows_sha256": sha((run_dir / "rows.jsonl").read_bytes()), "report": REPORT},
        "keep_rule": KEEP_RULE,
        "input_t3": INPUT_T3,
        "ids": [b["id"] for b in boards],
        "dropped": dropped,
        "one_of_two": one_of_two,
        "boards": boards,
    }
    return suite, details


def summary(suite: dict, details: list[dict]) -> dict:
    kept = [d for d in details if d["kept"]]
    mine = {d["board"]: d["input_t3"]["kinds"] for d in kept if d["input_t3"]["n"] > 0}
    have = all(d["builder_never_clean"] != "no file" for d in details)
    theirs = {d["board"]: d["builder_never_clean"] for d in details if d["builder_never_clean"]} if have else None
    out = {"suite": NAME, "kept": len(suite["ids"]), "dropped": [d["id"] for d in suite["dropped"]],
           "one_of_two": suite["one_of_two"], "files_ok": len(details) * len(FILES),
           "input_t3_above_0_kept": len(mine), "input_t3_above_0_all": sum(d["input_t3"]["n"] > 0 for d in details),
           "items_with_free": {d["board"]: d["input_t3"]["parts"]["with_free"] for d in details
                               if d["input_t3"]["parts"]["with_free"]},
           "items_other": {d["board"]: d["input_t3"]["parts"]["other"] for d in details
                           if d["input_t3"]["parts"]["other"]},
           "parts_total": {k: sum(d["input_t3"]["parts"][k] for d in kept) for k in PART_CLASSES},
           "tier_minus_input": {d["board"]: d["tier_minus_input"] for d in details if d["tier_minus_input"]},
           "excluded_items": {d["board"]: d["excluded_items"] for d in details if d["excluded_items"]},
           "smallest_kept": [d["board"] for d in sorted(kept, key=lambda d: (d["footprints"] or 0, d["board"]))[:3]]}
    if theirs is not None:
        out["builder_never_clean"] = len(theirs)
        out["equal_to_builder"] = sum(mine.get(b) == theirs.get(b) for b in set(mine) | set(theirs))
        out["differ_from_builder"] = sorted(b for b in set(mine) | set(theirs) if mine.get(b) != theirs.get(b))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build the release material of place-v1 (routes nothing).")
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 when a rebuild would change a file")
    a = ap.parse_args(argv)
    copy = copy_bytes()
    suite, details = build(sha(copy))
    text = (json.dumps(suite, indent=1) + "\n").encode()
    files = ((COPY, copy), (SUITE, text))
    changed = [rel(p) for p, b in files if not p.is_file() or p.read_bytes() != b]
    if not a.check:
        for p, b in files:
            p.write_bytes(b)
        DETAILS.parent.mkdir(parents=True, exist_ok=True)
        DETAILS.write_text(json.dumps(details, indent=1))
    print(json.dumps({**summary(suite, details), "suite_sha256": sha(text), "copy_sha256": sha(copy),
                      "check": a.check, "changed": changed}))
    return 1 if a.check and changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
