#!/usr/bin/env python3
"""E0 backfill under e10 (pcb-9v24): keep the KiCad DRC JSON of every scored dev-v2-rs2 board of an e10 run, and
recount T1 and T3 against the stored rows. The e10 form of scoreboard/tools/e0_backfill.py (e5/e6).

NOT A RESULT: no row, summary, verdict or champion changes. KiCad only: no routing.

Why a whole tiers() call, not e5's first-DRC replay: e10's metrics.tiers() refills zones under the rule set
(eval/refill.py) before its first DRC, splits errors by the designer list, and completes capped types on tiles
(eval/rulesets.complete_types) before it counts T3. A replay of "the first DRC" alone would need those steps written
again here. So this tool calls e10's own metrics.tiers(case input, copy of the stored routed board, runtime_s=<the
row's>, reference=<the case's>) exactly as eval/run_suite.py:run_one does at e10 (6be720d5, lines 95-135), with
one wrapper around eval.drc.run that only adds keep_json=<file> to each call. The first call is tiers()'s first DRC
(<board>.drc.json); later calls (tiles, pruning rounds) are kept as <board>.more/<k>.json. This file holds no
scoring rule of its own.

The scorer comes from --tree, a worktree whose eval/ is e10's content by scoreboard/tools/e10_tree_rule.py
(decide(): content == "e10"; eval/RELEASES is bookkeeping, so the e10 record line is read from the main tree's
eval/RELEASES), and whose tools/kicad-cli has e10's blob. The case inputs are built by the tree's own
eval.rs_cases.cases() (as run_suite does) under --cases; each case input's sha256 must equal the row's input_sha256
and the stored s0/input.kicad_pcb's; the stored routed board's sha256 must equal the row's routed_sha256.

THE CHECK (the bead's): the recounted T1 and T3 against the stored row. Mismatches are listed, never fixed. Beside
it, as counts: the rest of the tier vector (T0, T2, T3_all, T5, clean_pass, flags) and every stored detail key
(eval/run_suite.DETAIL_KEYS) against the row. --check (no KiCad) re-reads the kept files: every sha256 against the
index, and T1 and KiCad's own error count recounted from the first JSON with e10's pure functions
(metrics.count_shorts, metrics._error_count on drc.summarize).

Files: <run>/e0/<suite>/<board>.drc.json, <run>/e0/<suite>/<board>.more/<k>.json, <run>/e0/index.json. Written
once: a run with an index is skipped. Board folders are only read (the routed board is copied to a temp dir first).

  uv run python scoreboard/tools/e0_backfill_e10.py --tree <dir> --cases <dir> [--runs a,b] [--boards x,y --out-root <dir>]
  uv run python scoreboard/tools/e0_backfill_e10.py --tree <dir> --cases <dir> --check [--runs a,b]
  (either form: --summary <file> keeps the whole summary with every listed board)
KiCad runs on CPUs 8-15,24-31 (sched_setaffinity), at most 8 boards at a time (tiers() runs one KiCad at a time).
Prints one JSON summary.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e10_tree_rule as rule  # noqa: E402  (the guard: content map, decide)
from e9_tree_rule import tree_map  # noqa: E402

RELEASE, SUITE = "e10", "dev-v2-rs2"
CPUS = set(range(8, 16)) | set(range(24, 32))
WORKERS = 8
RUNS = {  # pcb-9v24 (LEAD PLAN c20261022-030943-c1): the champion's run first, then the e10 bar run
    "fr-keepout@v37-e10-r1": "pcb-9v24: v37 screen run 1 (the champion's)",
    "fr-keepout@v34-e10-r1": "pcb-9v24: v34 bar run 1",
}
TIER_KEYS = ("T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors", "T3_all",
             "T4_constraint_violations", "T5_wl_ratio", "T5_vias", "T5_runtime_s", "clean_pass", "flags")
META_KEYS = ("candidate", "suite", "suite_version", "suite_sha256", "evaluator", "eval_commit", "kicad_version",
             "budget", "started", "finished")
WHAT = (__doc__ or "").split("\n\n")[2]


def sha256(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def tree_verdict(tree: Path) -> dict:
    """e10's guard on the tree's eval/ (RELEASES read from the main tree) + tools/kicad-cli's blob at e10."""
    t, _rel, ok = tree_map(tree)
    d = rule.decide(t, (ROOT / "eval/RELEASES").read_text(), rule.content(ROOT), ok)
    want = subprocess.run(["git", "rev-parse", f"{rule.RELEASE_COMMIT}:tools/kicad-cli"], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.strip()
    d["kicad_cli_blob_ok"] = git_blob_sha((tree / "tools/kicad-cli").read_bytes()) == want
    d["pass"] = d["content"] == RELEASE and d["releases_has_e10_line"] and d["git_ok"] and d["kicad_cli_blob_ok"]
    return d


def compare(stored: dict | None, got: dict) -> dict:
    """Status of one row from its stored tiers dict and the recount (tiers() cut to DETAIL_KEYS). Pure."""
    s = stored or {}
    if "error" in got:
        return {"status": "replay failed"}
    g = got["tiers"]
    out = {"T1": s.get("T1_shorts") == g.get("T1_shorts"), "T3": s.get("T3_drc_errors") == g.get("T3_drc_errors")}
    out["tiers_differ"] = [k for k in TIER_KEYS if s.get(k) != g.get(k)]
    sd, gd = s.get("detail") or {}, g.get("detail") or {}
    out["detail_differ"] = sorted(k for k in set(sd) | set(gd) if sd.get(k) != gd.get(k))
    if s.get("T1_shorts") is None or s.get("T3_drc_errors") is None:
        return out | {"status": "error row"}
    return out | {"status": "same" if out["T1"] and out["T3"] else "differs"}


_TREE = None
CALLS: list = []


def init(tree: str) -> None:
    global _TREE
    _TREE = Path(tree)
    sys.path.insert(0, tree)
    os.chdir(tree)


def probe(_=None) -> dict:
    from eval import drc, metrics, run_suite, sexpr
    v = subprocess.run([str(drc.KICAD_CLI), "version"], capture_output=True, text=True).stdout.strip()
    return {"evaluator": metrics.EVALUATOR, "kicad_cli": v, "kicad_cli_path": str(drc.KICAD_CLI),
            "modules_in_tree": all(Path(str(m.__file__)).resolve().is_relative_to(str(_TREE))
                                   for m in (drc, metrics, run_suite, sexpr))}


def build_cases(dest: str) -> dict:
    """The suite's cases as eval/run_suite.run builds them at e10 (rs_cases.cases under dest)."""
    from eval import rs_cases, w1_cases
    from eval.suites import build
    s = rs_cases.resolve(w1_cases.resolve(SUITE))
    cases = rs_cases.cases(build.manifest_path(s), dest)
    return {"suite_sha256": build.sha256(build.manifest_path(s)),
            "cases": {c["id"]: {"input": c["input"], "reference": c.get("reference")} for c in cases}}


def _recording_run(orig, first: Path, more: Path):
    def run(board, *a, keep_json=None, **kw):
        if keep_json is not None:
            raise RuntimeError("tiers() passed keep_json itself: the wrapper would change a call")
        k = len(CALLS)
        if k:
            more.mkdir(parents=True, exist_ok=True)
        path = first if k == 0 else more / f"{k}.json"
        r = orig(board, *a, keep_json=path, **kw)
        CALLS.append({"k": k, "board": Path(board).name, "file": str(path.name if k == 0 else f"{more.name}/{k}.json"),
                      "sha256": sha256(path), "violations": len(r["report"].get("violations") or [])
                      if isinstance(r, dict) and r.get("report") else None})
        return r
    return run


def work(job: dict) -> dict:
    """One row: e10's tiers() on a copy of the stored routed board, every DRC JSON kept."""
    from eval import drc, metrics, run_suite
    src, inp_s0, rtd = Path(job["case_input"]), Path(job["input_s0"]), Path(job["routed"])
    first, more = Path(job["dest"]), Path(job["dest"]).with_name(Path(job["dest"]).name[:-len(".drc.json")] + ".more")
    got: dict = {"key": job["key"]}
    try:
        if not rtd.is_file():
            return got | {"skip": "no routed board"}
        sha = {"input": sha256(src), "input_s0": sha256(inp_s0), "routed": sha256(rtd)}
        if sha != job["sha"]:
            return got | {"skip": "a board is not the row's: sha256 differs", "sha": sha}
        CALLS.clear()
        orig = drc.run
        drc.run = _recording_run(orig, first, more)
        try:
            with tempfile.TemporaryDirectory(prefix="e0e10-") as tds:
                out = Path(tds) / "routed.kicad_pcb"
                shutil.copyfile(rtd, out)
                copied = {}
                for ext in (*run_suite.PROJECT_EXTS, run_suite.NECKS_SUFFIX):  # run_one's order: stored, else src
                    for s in (rtd.with_suffix(ext), src.with_suffix(ext)):
                        if s.exists():
                            shutil.copyfile(s, out.with_suffix(ext))
                            copied[ext] = "stored" if s.parent == rtd.parent else "case input"
                            break
                t0 = time.monotonic()
                t = metrics.tiers(src, out, runtime_s=job["runtime_s"], reference=job["reference"])
                got["tiers_s"] = round(time.monotonic() - t0, 1)
        finally:
            drc.run = orig
        t["detail"] = {k: t["detail"][k] for k in run_suite.DETAIL_KEYS if k in t["detail"]}  # run_suite.py:134
        for k in ("input", "routed"):  # paths of this replay's copies, not the row's
            t.pop(k, None)
        got.update({"tiers": t, "project_files": copied, "drc_calls": list(CALLS),
                    "sha_after": {"input": sha256(src), "input_s0": sha256(inp_s0), "routed": sha256(rtd)} == sha})
        if CALLS:
            rep = json.loads(first.read_text())
            got["kicad_errors_first"] = metrics._error_count(drc.summarize(rep) | {"report": rep})[0]
    except Exception as e:  # noqa: BLE001 - a failed row is listed, the others go on
        got["error"] = f"{type(e).__name__}: {e}"[:300]
    return got


def recheck(job: dict) -> dict:
    """--check: the kept files against the index; T1 and KiCad's error count from the first JSON. No KiCad."""
    from eval import drc, metrics, sexpr
    e, base = job["entry"], Path(job["dest"]).parent
    out = {"key": job["key"], "files_ok": True}
    rc = e["recount"]
    for c in rc.get("drc_calls") or []:
        f = base / c["file"]
        if not f.is_file() or sha256(f) != c["sha256"]:
            out["files_ok"] = False
    if not rc.get("drc_calls"):
        return out | {"no_calls": True}
    rep = json.loads(Path(job["dest"]).read_text())
    tree = sexpr.parse_file(job["routed"])
    metrics._normalize_uuids(tree)
    out["T1"] = metrics.count_shorts(rep, metrics.item_nets(tree))[0]
    out["kicad_errors_first"] = metrics._error_count(drc.summarize(rep) | {"report": rep})[0]
    out["same"] = out["T1"] == rc["tiers"].get("T1_shorts") and out["kicad_errors_first"] == rc.get("kicad_errors_first")
    return out


def jobs_of(run: str, base: Path, out_root: Path, boards, cases: dict) -> tuple[list[dict], dict, dict]:
    jobs, rows = [], {}
    m = json.loads((base / run / SUITE / "summary.json").read_text()).get("meta") or {}
    spec = m.get("spec") or {}
    meta = {k: m[k] for k in META_KEYS if k in m} | {"version": spec.get("version"), "run_of": (spec.get("run") or {}).get("of")}
    for line in (base / run / SUITE / "results.jsonl").read_text().splitlines():
        row = json.loads(line)
        if boards and row["board"] not in boards:
            continue
        if row.get("seed", 0) != 0:
            raise SystemExit(f"STOP: {run}/{row['board']} has seed {row['seed']}: one file per board")
        d, c = base / run / SUITE / row["board"] / "s0", cases[row["board"]]
        rows[row["board"]] = row
        jobs.append({"key": row["board"], "case_input": c["input"], "reference": c["reference"],
                     "input_s0": str(d / "input.kicad_pcb"), "routed": str(d / "routed.kicad_pcb"),
                     "runtime_s": row.get("runtime_s"),
                     "dest": str(out_root / run / "e0" / SUITE / f"{row['board']}.drc.json"),
                     "sha": {"input": row.get("input_sha256"), "input_s0": row.get("input_sha256"),
                             "routed": row.get("routed_sha256")}})
    return jobs, rows, meta


def count(index: dict) -> dict:
    c = {"rows": 0, "drc_json": 0, "drc_more": 0, "same": 0, "differs": 0, "error row": 0, "skipped": 0,
         "replay failed": 0, "tiers_all_same": 0, "detail_all_same": 0, "capped_rows": 0, "listed": []}
    for board, e in index["boards"].items():
        c["rows"] += 1
        s, rc, st = e["same"], e["recount"], e["same"]["status"]
        c[st if st in c else "skipped"] += 1
        calls = rc.get("drc_calls") or []
        c["drc_json"] += 1 if calls else 0
        c["drc_more"] += max(0, len(calls) - 1)
        c["tiers_all_same"] += 1 if s.get("tiers_differ") == [] else 0
        c["detail_all_same"] += 1 if s.get("detail_differ") == [] else 0
        c["capped_rows"] += 1 if ((rc.get("tiers") or {}).get("detail") or {}).get("capped_types") else 0
        if st not in ("same",) or s.get("tiers_differ") or s.get("detail_differ"):
            t = e["tiers"]
            c["listed"].append({"board": board, "status": st, "tiers_differ": s.get("tiers_differ"),
                                "detail_differ": s.get("detail_differ"),
                                "stored": {"T1": t.get("T1_shorts"), "T3": t.get("T3_drc_errors")},
                                "recount": {"T1": (rc.get("tiers") or {}).get("T1_shorts"),
                                            "T3": (rc.get("tiers") or {}).get("T3_drc_errors"),
                                            "skip": rc.get("skip"), "error": rc.get("error")}})
    return c


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--cases", required=True, help="where the tree's rs_cases.cases() builds the case inputs")
    ap.add_argument("--runs")
    ap.add_argument("--boards")
    ap.add_argument("--out-root", help="write <out-root>/<run>/e0/... instead of runs/eval/<run>/e0/ (a trial)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--summary", help="also write the whole summary (with every listed board) to this file")
    a = ap.parse_args()
    t0, tree, base = time.monotonic(), Path(a.tree).resolve(), ROOT / "runs/eval"
    out_root = Path(a.out_root).resolve() if a.out_root else base
    runs = a.runs.split(",") if a.runs else list(RUNS)
    boards = set(a.boards.split(",")) if a.boards else None
    if [r for r in runs if r not in RUNS]:
        raise SystemExit(f"STOP: not in RUNS: {[r for r in runs if r not in RUNS]}")
    if boards and not a.out_root:
        raise SystemExit("STOP: --boards is a trial: give --out-root (a run's index is written once, whole)")
    tv = tree_verdict(tree)
    if not tv["pass"]:
        raise SystemExit("STOP: the tree is not e10's: " + json.dumps(tv)[:700])
    head = {"release": RELEASE, "release_commit": rule.RELEASE_COMMIT, "scorer_tree": str(tree),
            "tree_rule": {k: tv[k] for k in ("guard", "content", "content_sha256", "files", "releases_has_e10_line",
                                             "kicad_cli_blob_ok")},
            "tool": "scoreboard/tools/e0_backfill_e10.py", "tool_sha256": sha256(__file__)}
    os.sched_setaffinity(0, CPUS)
    summary = {"mode": "check" if a.check else "backfill", **head, "runs": {}, "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with ProcessPoolExecutor(WORKERS, initializer=init, initargs=(str(tree),)) as ex:
        pr = ex.submit(probe).result()
        summary["probe"] = pr
        if pr["evaluator"] != RELEASE or not pr["modules_in_tree"]:
            raise SystemExit("STOP: the scorer imported is not e10's: " + json.dumps(pr))
        cs = ex.submit(build_cases, str(Path(a.cases).resolve())).result()
        for run in runs:
            idx = out_root / run / "e0" / "index.json"
            jobs, rows, meta = jobs_of(run, base, out_root, boards, cs["cases"])
            if meta.get("suite_sha256") != cs["suite_sha256"] or meta.get("evaluator") != RELEASE:
                raise SystemExit(f"STOP: {run} was not scored on this suite manifest under e10: {meta}")
            if a.check:
                if not idx.is_file():
                    summary["runs"][run] = {"not_started": True}
                    continue
                index = json.loads(idx.read_text())
                for j in jobs:
                    j["entry"] = index["boards"][j["key"]]
                res = list(ex.map(recheck, jobs))
                summary["runs"][run] = count(index) | {
                    "check_files_bad": [r["key"] for r in res if not r["files_ok"]],
                    "check_differs": [r["key"] for r in res if r.get("same") is False],
                    "check_recounted": sum(1 for r in res if "same" in r)}
                continue
            if idx.exists():
                summary["runs"][run] = {"skipped": "index exists (written once)"}
                continue
            (out_root / run / "e0" / SUITE).mkdir(parents=True, exist_ok=True)
            index = {**head, "run_id": run, "why_in_list": RUNS[run], "what": WHAT, "kicad_cli": pr["kicad_cli"],
                     "suite": SUITE, "suite_sha256": cs["suite_sha256"], "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
                     "meta": meta, "boards": {}}
            for got in ex.map(work, jobs):
                board = got.pop("key")
                row = rows[board]
                t = dict(row.get("tiers") or {})
                t.pop("detail", None)
                index["boards"][board] = {"tiers": t, "routed_sha256": row.get("routed_sha256"),
                                          "input_sha256": row.get("input_sha256"), "recount": got,
                                          "same": compare(row.get("tiers"), got) if "skip" not in got
                                          else {"status": got["skip"]}}
            index["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            idx.write_text(json.dumps(index, indent=1))
            summary["runs"][run] = count(index)
    summary["finished"], summary["wall_s"] = time.strftime("%Y-%m-%dT%H:%M:%S"), round(time.monotonic() - t0, 1)
    summary["uptime"] = subprocess.run(["uptime"], capture_output=True, text=True).stdout.strip()
    short = {k: summary[k] for k in ("mode", "release", "wall_s")}
    short["per_run"] = {r: {k: (len(v[k]) if isinstance(v[k], list) else v[k]) for k in v}
                        for r, v in summary["runs"].items()}
    if a.summary:
        Path(a.summary).write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(short))


if __name__ == "__main__":
    main()
