#!/usr/bin/env python3
"""E0 backfill for released rows (pcb-eur): keep each scored board's KiCad DRC JSON in its run folder and
recount T1 and T3 from it.

NOT A RESULT: no row, summary, verdict or champion changes. KiCad DRC only: no routing, no pruning rounds.

For every row of the runs in RUNS, on the routed board AS STORED (its sha256 and the input's must equal the
row's), the first DRC of metrics.tiers() is made again with the release's own functions, in tiers()'s order
(eval/metrics.py lines 337-359 at the e5 release commit):
  tree = sexpr.parse_file(routed); n = metrics._normalize_uuids(tree)
  r = drc.run(routed, or the normalized copy if n > 0; rules_from=input, severity_overrides=metrics.POLICY,
              return_report=True, keep_json=<run>/e0/<suite>/<board>.drc.json)
  T1 = metrics.count_shorts(r["report"], metrics.item_nets(tree))[0]
  T3 = metrics._error_count(r)[0] + len(metrics.own_checks(tree, width_floor(input), track_keys(input)))
The functions come from --tree, a copy of the repository whose eval/ files and tools/kicad-cli are checked blob by
blob against the release commit (eval/RELEASES; eval/VERSION and eval/RELEASES themselves are not compared) before
any DRC. This file calls them; it holds no scoring rule of its own.

THE CHECK (the bead's): regenerated T1 and T3 against the stored row. Mismatches are listed, never fixed.
Beside it, as counts only: error_types, capped_types and kicad_version against the row's detail; and, where the
row has prune_rounds 0 and the report is under the 499 cap, the report's unconnected count against the row's
unconnected_legal (the only rows whose T2 needs no pruning report). T0, T5 and the T2 of pruned rows are NOT
recounted here: the pruning rounds' reports are not made again (scoreboard/tools/tiers_rescore.py does a whole
tiers() call). An error row (T1 and T3 stored as null) gets its JSON and the error_types comparison only.

Files: <run>/e0/<suite>/<board>.drc.json and <run>/e0/index.json (release, release commit, suite, version, the
stored tier vector and the recount per board). Written once: a run with an index is skipped. Board folders are not
touched (the load-window tools read their file times). --check recounts from the kept JSON files without KiCad and
compares with the index and the rows.

  uv run python scoreboard/tools/e0_backfill.py --tree <dir> [--runs a,b] [--boards x,y] [--out-root <dir>]
  uv run python scoreboard/tools/e0_backfill.py --tree <dir> --check
  uv run python scoreboard/tools/e0_backfill.py --tree <dir> --summary <file.json>     (from the indexes, no KiCad)
KiCad runs on CPUs 8-15,24-31 (sched_setaffinity), 8 at a time. Prints one JSON summary.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RELEASE = "e5"
BOOKKEEPING = ("eval/VERSION", "eval/RELEASES")  # as eval/baselines/publish.py
CPUS = set(range(8, 16)) | set(range(24, 32))
DEADLINE_S = 420.0  # no new run is started after this; a later call continues (runs with an index are skipped)
UNCONNECTED_CAP = 499  # only to choose the rows whose unconnected count is compared; the scorer's own is checked
BEAD = "named in pcb-eur"
LATER = "added: scored under e5 after pcb-eur's list was written"
RUNS = {
    "fr-keepout@v16-e5-aa1": BEAD, "fr-keepout@v16-e5-aa2": BEAD, "fr-keepout@v16-e5-aa3": BEAD,
    "freerouting-2.4.1-e5-aa1": BEAD, "fr-keepout@v20-e5": BEAD, "fr-keepout@v20-e5-rr": BEAD,
    "freerouting-2.5.0-e5-r1": BEAD, "freerouting-2.5.0-e5-r2": BEAD,
    "fr-keepout@v21-e5": LATER, "fr-keepout@v21-e5-rr": LATER, "fr-keepout@v21-e5-win": LATER,
}
SUITES = ("dev-v2", "dev")
META_KEYS = ("candidate", "suite", "suite_version", "suite_sha256", "evaluator", "eval_commit", "kicad_version",
             "started", "finished")
WHAT = (__doc__ or "").split("\n\n")[2]


def sha256(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def release_commit(name: str, releases: Path) -> str | None:
    for ln in releases.read_text().splitlines():
        t = ln.split("#", 1)[0].split()
        if len(t) >= 2 and t[0] == name:
            return t[1]
    return None


def tree_check(tree: Path, listing: str) -> dict:
    """Compare the tree's files with `git ls-tree -r <commit> -- eval tools/kicad-cli` output. Extra .py files
    under the tree's eval/ are bad too (they could shadow or add imports)."""
    want, bad = {}, []
    for ln in listing.splitlines():
        meta, path = ln.split("\t", 1)
        if path not in BOOKKEEPING:
            want[path] = meta.split()[2]
    for path, blob in sorted(want.items()):
        f = tree / path
        if not f.is_file() or git_blob_sha(f.read_bytes()) != blob:
            bad.append(path)
    extra = sorted(str(p.relative_to(tree)) for p in (tree / "eval").rglob("*.py")
                   if str(p.relative_to(tree)) not in want)
    return {"files": len(want), "differ": bad, "extra_py": extra}


def compare(stored: dict | None, got: dict) -> dict:
    """Status of one row from its stored tiers dict and the recount. Pure: no file is read."""
    t = stored or {}
    d = t.get("detail") or {}
    if "error" in got:
        return {"status": "drc failed"}
    out = {"error_types": d.get("error_types") == got["error_types"] if "error_types" in d else None,
           "capped_types": d.get("capped_types") == got["capped_types"] if "capped_types" in d else None,
           "kicad_version": d.get("kicad_version") == got["kicad_version"] if "kicad_version" in d else None,
           "unconnected": None}
    if t.get("T1_shorts") is None or t.get("T3_drc_errors") is None:
        return out | {"status": "error row", "T1": None, "T3": None}
    out["T1"], out["T3"] = t["T1_shorts"] == got["T1"], t["T3_drc_errors"] == got["T3"]
    if d.get("prune_rounds") == 0 and d.get("unconnected_legal") is not None and got["unconnected"] < UNCONNECTED_CAP:
        out["unconnected"] = d["unconnected_legal"] == got["unconnected"]
    return out | {"status": "same" if out["T1"] and out["T3"] else "differs"}


_TREE = None


def init(tree: str) -> None:
    global _TREE
    _TREE = Path(tree)
    sys.path.insert(0, tree)


def probe(_=None) -> dict:
    from eval import drc, metrics, sexpr
    v = subprocess.run([str(drc.KICAD_CLI), "version"], capture_output=True, text=True).stdout.strip()
    return {"evaluator": metrics.EVALUATOR, "unconnected_cap": metrics.UNCONNECTED_CAP, "kicad_cli": v,
            "modules_in_tree": all(Path(str(m.__file__)).resolve().is_relative_to(str(_TREE))
                                   for m in (drc, metrics, sexpr)),
            "kicad_cli_path": str(drc.KICAD_CLI)}


def work(job: dict) -> dict:
    """One row: the first DRC of tiers() again (or, with job["kept"], its kept JSON) and the T1/T3 recount."""
    from eval import drc, metrics, sexpr
    inp, rtd, dest = Path(job["input"]), Path(job["routed"]), Path(job["dest"])
    got: dict = {"key": job["key"]}
    try:
        if not rtd.is_file():
            return got | {"skip": "no routed board"}
        sha = {"input": sha256(inp), "routed": sha256(rtd)}
        if sha != job["sha"]:
            return got | {"skip": "stored board is not the row's: sha256 differs", "sha": sha}
        tree = sexpr.parse_file(rtd)
        n = metrics._normalize_uuids(tree)
        if job["kept"]:
            raw = dest.read_text()
            report = json.loads(raw)
            r = drc.summarize(report) | {"report": report}
        else:
            with tempfile.TemporaryDirectory(prefix="e0bf-") as tds:
                work_board = rtd if n == 0 else metrics._write(tree, Path(tds) / "routed.kicad_pcb")
                r = drc.run(work_board, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True,
                            keep_json=dest)
            got["drc_runtime_s"] = r["runtime_s"]
        own = metrics.own_checks(tree, metrics.width_floor(inp), metrics.track_keys(sexpr.parse_file(inp)))
        n_err, err_types = metrics._error_count(r)
        for o in own:
            err_types[o["type"]] = err_types.get(o["type"], 0) + 1
        t1, _ = metrics.count_shorts(r["report"], metrics.item_nets(tree))
        capped = sorted(t for t, sev in r["by_type"].items()
                        if t != "unconnected_items" and sum(sev.values()) >= metrics.VIOLATION_CAP)
        got.update({"T1": t1, "T3": n_err + len(own), "error_types": err_types, "capped_types": capped,
                    "unconnected": r["unconnected"], "excluded": r["excluded"], "kicad_version": r["kicad_version"],
                    "uuids_assigned": n, "own_checks": len(own), "drc_json_sha256": sha256(dest),
                    "sha_after": {"input": sha256(inp), "routed": sha256(rtd)} == sha})
    except Exception as e:  # noqa: BLE001 - a failed row is listed, the others go on
        got["error"] = f"{type(e).__name__}: {e}"[:300]
    return got


def jobs_of(run: str, base: Path, out_root: Path, boards, kept: bool) -> tuple[list[dict], dict, dict]:
    jobs, rows, meta = [], {}, {}
    for suite in SUITES:
        rj = base / run / suite / "results.jsonl"
        if not rj.is_file():
            continue
        m = json.loads((base / run / suite / "summary.json").read_text()).get("meta") or {}
        spec = m.get("spec") or {}
        meta[suite] = {k: m[k] for k in META_KEYS if k in m} | {
            "version": spec.get("version"), "run_of": (spec.get("run") or {}).get("of")}
        for line in rj.read_text().splitlines():
            row = json.loads(line)
            if boards and row["board"] not in boards:
                continue
            if row.get("seed", 0) != 0:
                raise SystemExit(f"STOP: {run}/{suite}/{row['board']} has seed {row['seed']}: one file per board")
            d = base / run / suite / row["board"] / "s0"
            key = f"{suite}/{row['board']}"
            rows[key] = row
            jobs.append({"key": key, "input": str(d / "input.kicad_pcb"), "routed": str(d / "routed.kicad_pcb"),
                         "dest": str(out_root / run / "e0" / suite / f"{row['board']}.drc.json"), "kept": kept,
                         "sha": {"input": row.get("input_sha256"), "routed": row.get("routed_sha256")}})
    return jobs, rows, meta


def count(index: dict) -> dict:
    c = {"rows": 0, "drc_json": 0, "same": 0, "differs": 0, "error row": 0, "skipped": 0, "drc failed": 0,
         "error_types_same": 0, "error_types_compared": 0, "unconnected_same": 0, "unconnected_compared": 0,
         "kicad_version_same": 0, "capped_rows": 0, "listed": []}
    for suite, rows in index["suites"].items():
        for board, e in rows.items():
            c["rows"] += 1
            s, rc, st = e["same"], e["recount"], e["same"]["status"]
            c[st if st in c else "skipped"] += 1
            c["drc_json"] += 1 if rc.get("drc_json_sha256") else 0
            for k in ("error_types", "unconnected"):
                if s.get(k) is not None:
                    c[k + "_compared"] += 1
                    c[k + "_same"] += 1 if s[k] else 0
            c["kicad_version_same"] += 1 if s.get("kicad_version") else 0
            c["capped_rows"] += 1 if rc.get("capped_types") else 0
            if st not in ("same", "error row") or s.get("error_types") is False or s.get("unconnected") is False:
                t = e["tiers"]
                c["listed"].append({"board": f"{suite}/{board}", "status": st, "same": s,
                                    "stored": {"T1": t.get("T1_shorts"), "T3": t.get("T3_drc_errors")},
                                    "recount": {k: rc.get(k) for k in ("T1", "T3", "unconnected", "error_types",
                                                                       "skip", "error")}})
    return c


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--runs")
    ap.add_argument("--boards")
    ap.add_argument("--out-root", help="write <out-root>/<run>/e0/... instead of runs/eval/<run>/e0/ (a trial)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--summary")
    a = ap.parse_args()
    t0, tree, base = time.monotonic(), Path(a.tree).resolve(), ROOT / "runs/eval"
    out_root = Path(a.out_root).resolve() if a.out_root else base
    runs = a.runs.split(",") if a.runs else list(RUNS)
    boards = set(a.boards.split(",")) if a.boards else None
    unknown = [r for r in runs if r not in RUNS]
    if unknown:
        raise SystemExit(f"STOP: not in RUNS: {unknown}")
    if boards and not a.out_root:
        raise SystemExit("STOP: --boards is a trial: give --out-root (a run's index is written once, whole)")
    commit = release_commit(RELEASE, ROOT / "eval/RELEASES")
    if not commit:
        raise SystemExit(f"STOP: eval/RELEASES has no line for {RELEASE}")
    listing = subprocess.run(["git", "ls-tree", "-r", commit, "--", "eval", "tools/kicad-cli"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
    tc = tree_check(tree, listing)
    head = {"release": RELEASE, "release_commit": commit, "scorer_tree": str(tree), "tree_check": tc,
            "tool": "scoreboard/tools/e0_backfill.py", "tool_sha256": sha256(__file__)}
    if tc["differ"] or tc["extra_py"] or tc["files"] < 10:
        raise SystemExit("STOP: the tree is not the release's: " + json.dumps(tc)[:600])
    os.sched_setaffinity(0, CPUS)
    summary = {"mode": "check" if a.check else "summary" if a.summary else "backfill", **head, "runs": {},
               "not_started": [], "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with ProcessPoolExecutor(8, initializer=init, initargs=(str(tree),)) as ex:
        pr = ex.submit(probe).result()
        summary["probe"] = pr
        if pr["evaluator"] != RELEASE or not pr["modules_in_tree"] or pr["unconnected_cap"] != UNCONNECTED_CAP:
            raise SystemExit("STOP: the scorer imported is not the release's: " + json.dumps(pr))
        for run in runs:
            idx = out_root / run / "e0" / "index.json"
            if a.summary or a.check:
                if not idx.is_file():
                    summary["not_started"].append(run)
                    continue
                index = json.loads(idx.read_text())
                if a.check:
                    jobs, rows, _ = jobs_of(run, base, out_root, boards, kept=True)
                    diff = []
                    for got in ex.map(work, jobs):
                        suite, board = got["key"].split("/", 1)
                        e = index["suites"][suite][board]
                        if not e["recount"].get("drc_json_sha256"):
                            continue
                        again = compare(rows[got["key"]].get("tiers"), got)
                        keys = ("T1", "T3", "error_types", "unconnected", "drc_json_sha256")
                        if again != e["same"] or any(got.get(k) != e["recount"].get(k) for k in keys):
                            diff.append(got["key"])
                    summary["runs"][run] = count(index) | {"check_differs": diff}
                else:
                    summary["runs"][run] = count(index)
                continue
            if idx.exists():
                summary["runs"][run] = {"skipped": "index exists (written once)"}
                continue
            if time.monotonic() - t0 > DEADLINE_S:
                summary["not_started"].append(run)
                continue
            jobs, rows, meta = jobs_of(run, base, out_root, boards, kept=False)
            for suite in meta:
                (out_root / run / "e0" / suite).mkdir(parents=True, exist_ok=True)
            index = {**head, "run_id": run, "why_in_list": RUNS[run], "what": WHAT,
                     "kicad_cli": pr["kicad_cli"], "started": time.strftime("%Y-%m-%dT%H:%M:%S"), "meta": meta,
                     "suites": {s: {} for s in meta}}
            for got in ex.map(work, jobs):
                suite, board = got.pop("key").split("/", 1)
                row = rows[f"{suite}/{board}"]
                t = dict(row.get("tiers") or {})
                t.pop("detail", None)
                index["suites"][suite][board] = {"tiers": t, "routed_sha256": row.get("routed_sha256"),
                                                 "input_sha256": row.get("input_sha256"), "recount": got,
                                                 "same": compare(row.get("tiers"), got) if "skip" not in got
                                                 else {"status": got["skip"]}}
            index["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            idx.write_text(json.dumps(index, indent=1))
            summary["runs"][run] = count(index)
    summary["finished"], summary["wall_s"] = time.strftime("%Y-%m-%dT%H:%M:%S"), round(time.monotonic() - t0, 1)
    summary["uptime"] = subprocess.run(["uptime"], capture_output=True, text=True).stdout.strip()
    tot = {k: sum(r.get(k, 0) for r in summary["runs"].values() if isinstance(r.get(k, 0), int))
           for k in ("rows", "drc_json", "same", "differs", "error row", "skipped", "drc failed",
                     "error_types_same", "error_types_compared", "unconnected_same", "unconnected_compared",
                     "kicad_version_same", "capped_rows")}
    summary["total"] = tot | {"listed": sum(len(r.get("listed", [])) for r in summary["runs"].values()),
                              "check_differs": sum(len(r.get("check_differs", [])) for r in summary["runs"].values())}
    if a.summary:
        Path(a.summary).write_text(json.dumps(summary, indent=1) + "\n")
    short = {k: summary[k] for k in ("mode", "release", "release_commit", "wall_s", "not_started", "total")}
    short["tree_files_checked"], short["per_run"] = tc["files"], {
        r: (v if "skipped" in v and len(v) == 1 else [v["rows"], v["drc_json"], v["same"], v["differs"],
                                                       v["error row"], len(v["listed"])])
        for r, v in summary["runs"].items()}
    print(json.dumps(short))


if __name__ == "__main__":
    main()
