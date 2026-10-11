#!/usr/bin/env python3
"""The three composed e7 runs of fr-keepout@v21 as run folders (pcb-cead; release e7 step 3). Row source only.

usage: uv run python scoreboard/tools/compose_e7.py [--check]      (--check writes nothing and compares bytes)

Rule (runs/referee/e7-rescore/PLAN.md lines 22-39, fixed in pcb-bmpf before any e7 row existed; numbering in
runs/referee/e7-fresh/numbering.json, written before the fresh job was launched):
  dev-v2  composed run N = the rows of fresh run N (fr-keepout@v21-e7-freshN) on the 2 boards of numbering "two"
          + on each of the other 54 boards the row of stored run fr-keepout@v21-e6-aaN scored again under e7.
  dev-v1  composed run N = the 97 rows of stored run N scored again under e7 (no fresh run; letter A of the
          pad-model request).
A row scored again is the stored row with its tier vector replaced by the one eval.metrics.tiers() gave under e7
(scoreboard/tools/tiers_rescore.py, pcb-iy84); board, seed, status, runtime_s, hashes and candidate_info stay the
stored row's. No row is routed or scored here, and no row is chosen by its value: the rule names every row.

Witness of a row scored again (replaces what a routing job's record and a stored aggregate say for a normal run;
bead rule R2): its table.json row has exit 0, evaluator e7, cap 200 and the three sha_ok flags; the child's input
and routed sha256 are the stored row's; the child's tier vector says e7 and agrees with tiers-full.json on T0..T5,
clean_pass and flags; the table's head differs from the release commit in eval/RELEASES only, with a clean eval/.

Writes runs/eval/fr-keepout@v21-e7-c{1,2,3}/{dev-v2,dev}/ (results.jsonl, summary.json with meta.composed,
COMPOSED.json, and per board a link s0 -> the folder of the routing run that made the board, so cpu.json and
candidate.log are the routing's own) and runs/referee/e7-step3/composed-record.json. Prints one JSON line without
any tier value. Exit 1 and nothing written if a check fails.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]  # the evaluator's code comes from here
ROOT = REPO                                 # run folders (tests move this one only)
sys.path.insert(0, str(REPO))
from eval import compare  # noqa: E402

RELEASE = "e7"
RELEASE_COMMIT = "fdd5eef"
PRUNE_CAP = 200
CHAMPION = "fr-keepout@v21"
ROUTER_COMMIT = "f5d8428"
SUITES = {"dev-v2": ("dev-v2", 56), "dev-v1": ("dev", 97)}  # label -> (run folder, expected rows)
FRESH_FOLDER = "dev-v2"
NUMBERING = "runs/referee/e7-fresh/numbering.json"
ROWS_MAP = "runs/referee/e7-rescore/rows_map.json"
STORED_RECORD = "runs/referee/e6-aa/job1-record.json"
FRESH_RECORD = "runs/referee/e7-fresh/job1-record.json"
OUT_RECORD = "runs/referee/e7-step3/composed-record.json"
ALLOWED_EVAL_DIFF = {"eval/RELEASES"}  # the release's own line; the scorer's code is the release commit's
TIER_KEYS = ("T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors", "T4_constraint_violations",
             "T5_wl_ratio", "T5_vias", "T5_runtime_s", "clean_pass", "flags")
RUNS = (1, 2, 3)  # the composed runs; a twin for another version overwrites these names (compose_v22_e7.py)
GENERATED_BY = "scoreboard/tools/compose_e7.py"
RECORD_NAME = "e7-composed"
RULE = ("composed run N = fresh run N's rows on the 2 boards of numbering.json 'two' (dev-v2 only) + the stored "
        "run N's other rows scored again under e7; PLAN.md lines 22-39 of runs/referee/e7-rescore")


def composed_id(n) -> str:
    return f"{CHAMPION}-{RELEASE}-c{n}"


def git(*args):
    p = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def last_json(path: Path) -> dict:
    if path.exists():
        for line in reversed(path.read_text(errors="replace").splitlines()):
            if line.startswith("{"):
                try:
                    x = json.loads(line)
                except ValueError:
                    continue
                if isinstance(x, dict) and "tiers" in x:
                    return x
    return {}


def read_run(rd: Path):
    s = json.loads((rd / "summary.json").read_text())
    rows = [json.loads(ln) for ln in (rd / "results.jsonl").read_text().splitlines() if ln.strip()]
    return s, rows


def rescored(run: str, folder: str, rows_map: list, problems: list) -> dict:
    """board -> the e7 tier vector of the stored run's row, with its witness (ok) and the hashes that were scored."""
    out = {}
    for e in rows_map:
        if e["run"] != run or e["suite"] != folder or e.get("extra"):
            continue
        tdir, tag = ROOT / e["out"], e["plan_label"]
        table = json.loads((tdir / "table.json").read_text())
        head = table.get("head") or {}
        if (head.get("evaluator") != RELEASE or head.get("cap") != PRUNE_CAP or head.get("eval_status")
                or table.get("child_evaluator_differs")):
            problems.append(f"{tag}: not a clean {RELEASE} re-score at cap {PRUNE_CAP}")
        names = git("diff", "--name-only", RELEASE_COMMIT, str(head.get("head")), "--", "eval")
        if names is None or set(names.split()) - ALLOWED_EVAL_DIFF:
            problems.append(f"{tag}: eval/ at the re-score differs from {RELEASE_COMMIT} outside {ALLOWED_EVAL_DIFF}")
        for t in table["rows"]:
            b = t["board"]
            child = last_json(tdir / t["name"] / "child.log")
            fp = tdir / t["name"] / "tiers-full.json"
            full = json.loads(fp.read_text()) if fp.exists() else {}
            tiers = child.get("tiers")
            sha = t.get("sha_ok") or {}
            ok = (t.get("exit") == 0 and not t.get("not_scored") and t.get("evaluator") == RELEASE
                  and t.get("cap") == PRUNE_CAP and len(sha) == 3 and all(v is True for v in sha.values())
                  and t.get("run") == run and isinstance(tiers, dict) and tiers.get("evaluator") == RELEASE
                  and full.get("evaluator") == RELEASE and all(tiers.get(k) == full.get(k) for k in TIER_KEYS))
            if b in out:
                problems.append(f"{tag}: a second re-scored row for {b}")
            out[b] = {"ok": ok, "tiers": tiers, "input_sha256": child.get("input_sha256"),
                      "routed_sha256": child.get("routed_sha256"), "label": tag, "out": e["out"],
                      "head": head.get("head")}
    return out


def record_of(path: str, run: str, folder: str, problems: list) -> dict:
    recs = json.loads((ROOT / path).read_text()).get("runs", [])
    rec = next((r for r in recs if r.get("id") == run and r.get("suite") == folder), None)
    if rec is None or rec.get("status") != "done" or rec.get("rc") != 0 or rec.get("router_commit") != ROUTER_COMMIT \
            or rec.get("censored"):
        problems.append(f"{run}/{folder}: job record missing, not done, censored or another router ({path})")
    return rec or {}


def compose(n: int, label: str, numbering: dict, rows_map: list, problems: list) -> dict:
    folder, expected = SUITES[label]
    c = numbering["composed"][str(n)]
    stored_id, fresh_id, cid = c["stored"], c["fresh"], composed_id(n)
    two = list(numbering["two"]) if folder == FRESH_FOLDER else []
    tag = f"{cid}/{folder}"
    s, rows = read_run(ROOT / "runs/eval" / stored_id / folder)
    if s["rows"] != rows or len(rows) != expected:
        problems.append(f"{tag}: the stored run has {len(rows)} rows (expected {expected}) or its summary rows differ")
    fs, frows = read_run(ROOT / "runs/eval" / fresh_id / FRESH_FOLDER)
    fmeta, fresh = fs["meta"], {r["board"]: r for r in frows}
    if fs.get("rows") != frows:
        problems.append(f"{tag}: the summary rows of fresh run {fresh_id} differ from its results.jsonl")
    if (fmeta.get("evaluator") != RELEASE or not str(fmeta.get("eval_commit", "")).startswith(RELEASE_COMMIT)
            or sorted(fmeta.get("subset") or []) != sorted(numbering["two"]) or sorted(fresh) != sorted(numbering["two"])
            or fmeta.get("kicad_version") != s["meta"].get("kicad_version")
            or fmeta.get("suite_sha256") != (s["meta"].get("suite_sha256") if folder == FRESH_FOLDER
                                             else fmeta.get("suite_sha256"))):
        problems.append(f"{tag}: fresh run {fresh_id} is not the {RELEASE} run of the 2 boards on this suite's files")
    gate = fmeta.get("canary_gate") or {}
    if not gate or gate.get("flagged") != gate.get("total") or gate.get("false_positives"):
        problems.append(f"{tag}: canary gate of {fresh_id}: {gate}")
    srec = record_of(STORED_RECORD, stored_id, folder, problems)
    frec = record_of(FRESH_RECORD, fresh_id, FRESH_FOLDER, problems)
    res = rescored(stored_id, folder, rows_map, problems)
    if sorted(res) != sorted(r["board"] for r in rows):
        problems.append(f"{tag}: the re-scored boards are not the stored run's boards")
    out_rows, source, links = [], {}, {}
    for r in rows:
        b = r["board"]
        if b in two:
            f = fresh.get(b)
            if (f is None or f.get("input_sha256") != r.get("input_sha256") or f.get("seed") != r.get("seed")
                    or (f.get("tiers") or {}).get("evaluator") != RELEASE):
                problems.append(f"{tag}: {b} has no fresh {RELEASE} row on the stored row's input")
                continue
            out_rows.append(f)
            source[b] = {"from": "fresh run", "run": fresh_id}
            links[b] = (f["seed"], f"../../../{fresh_id}/{FRESH_FOLDER}/{b}/s{f['seed']}")
        else:
            x = res.get(b) or {}
            if (not x.get("ok") or x.get("input_sha256") != r.get("input_sha256")
                    or x.get("routed_sha256") != r.get("routed_sha256") or r.get("routed_sha256") is None):
                problems.append(f"{tag}: {b} has no witnessed {RELEASE} row of the stored row's boards")
                continue
            old = r.get("tiers") or {}
            tiers = dict(x["tiers"]) | {"input": old.get("input"), "routed": old.get("routed")}
            out_rows.append(dict(r) | {"tiers": tiers})
            source[b] = {"from": "stored row scored again", "run": stored_id, "table": f"{x['out']}/table.json"}
            links[b] = (r["seed"], f"../../../{stored_id}/{folder}/{b}/s{r['seed']}")
    heads = sorted({str(x.get("head")) for x in res.values()})
    composed = {"rule": RULE, "n": n, "stored_run": f"runs/eval/{stored_id}/{folder}", "fresh_run":
                f"runs/eval/{fresh_id}/{FRESH_FOLDER}", "rows_fresh": sorted(b for b, v in source.items()
                                                                           if v["from"] == "fresh run"),
                "rows_scored_again": sum(1 for v in source.values() if v["from"] != "fresh run"),
                "rescore_heads": heads, "routed_under": {"evaluator": s["meta"].get("evaluator"),
                                                         "eval_commit": s["meta"].get("eval_commit")},
                "eval_commit_is": f"the fresh run's ({fresh_id}): the release commit; the rows scored again were "
                                  "scored at rescore_heads, whose eval/ differs from it in eval/RELEASES only",
                "canary_gate_is": f"the gate of {fresh_id} (the {RELEASE} scorer's; a re-score runs no gate)",
                "generated_by": GENERATED_BY}
    meta = dict(s["meta"]) | {"candidate": cid, "evaluator": RELEASE, "eval_commit": fmeta.get("eval_commit"),
                              "canary_gate": gate, "composed": composed}
    summary = {"meta": meta, "rows": out_rows, "aggregate": compare.aggregate(out_rows) if out_rows else {}}
    record = dict(srec) | {"id": cid, "dest": f"runs/eval/{cid}/{folder}", "rows": len(out_rows),
                           "composed_from": {"stored": {"record": STORED_RECORD, "id": stored_id},
                                             "fresh": {"record": FRESH_RECORD, "id": fresh_id,
                                                       "wall_s": frec.get("wall_s"), "cpu_s": frec.get("cpu_s"),
                                                       "used_rows": len(two)},
                                             "note": "status, rc, times, wall_s, cpu_s and load are the stored "
                                                     "routing run's; the re-score has no job record (its witness "
                                                     "is each row's table.json row)"}}
    files = {f"runs/eval/{cid}/{folder}/results.jsonl": "".join(json.dumps(r) + "\n" for r in out_rows),
             f"runs/eval/{cid}/{folder}/summary.json": json.dumps(summary, indent=1) + "\n",
             f"runs/eval/{cid}/{folder}/COMPOSED.json": json.dumps({"composed": composed, "rows": source},
                                                                    indent=1) + "\n"}
    return {"id": cid, "folder": folder, "files": files, "record": record, "rows": len(out_rows),
            "links": {f"runs/eval/{cid}/{folder}/{b}/s{seed}": tgt for b, (seed, tgt) in links.items()}}


def load_numbering() -> dict:
    return json.loads((ROOT / NUMBERING).read_text())


def main() -> int:
    check = "--check" in sys.argv[1:]
    numbering = load_numbering()
    rows_map = json.loads((ROOT / ROWS_MAP).read_text())
    problems: list = []
    parts = [compose(n, label, numbering, rows_map, problems) for n in RUNS for label in SUITES]
    files, links = {}, {}
    for p in parts:
        files |= p["files"]
        links |= p["links"]
    files[OUT_RECORD] = json.dumps({"name": RECORD_NAME, "release_commit": RELEASE_COMMIT, "evaluator": RELEASE,
                                    "rule": RULE, "runs": [p["record"] for p in parts]}, indent=1) + "\n"
    short = {"problems": problems[:10], "n_problems": len(problems), "check": check,
             "runs": {f"{p['id']}/{p['folder']}": p["rows"] for p in parts}, "links": len(links), "written": 0}
    if check:
        diff = [f for f, text in files.items() if not (ROOT / f).exists() or (ROOT / f).read_text() != text]
        diff += [k for k, tgt in links.items() if not (ROOT / k).is_symlink() or os.readlink(ROOT / k) != tgt]
        short["differs_from_disk"] = len(diff)
        short["first_differing"] = diff[:3]
        problems += [f"{f} differs from the composed bytes" for f in diff]
    elif not problems:
        for f, text in files.items():
            (ROOT / f).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / f).write_text(text)
        for k, tgt in links.items():
            p = ROOT / k
            p.parent.mkdir(parents=True, exist_ok=True)
            if p.is_symlink():
                p.unlink()
            p.symlink_to(tgt)
            if not (p / "cpu.json").exists():
                problems.append(f"{k}: the linked routing folder has no cpu.json")
        short["written"] = len(files)
    short["n_problems"], short["problems"] = len(problems), problems[:10]
    print(json.dumps(short))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
