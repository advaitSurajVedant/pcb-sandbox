"""Run one candidate on one suite and score every board (eval/PROTOCOL.md §3-4, §7).

Candidate spec (JSON): {"id", "command": [... "{input}" "{output}" "{budget_s}" "{seed}" ...], "seeds": [0, ...],
"cwd": optional, relative to the repo root}. For every board and seed the harness copies the frozen input
(+ project files) into runs/eval/<id>/<suite>/<board>/s<seed>/, runs the command with a wall-clock limit of the
manifest's budget (process group killed at the limit), and scores the output with metrics.tiers against the
frozen, hash-checked input and its reference. Exceeding the budget, a non-zero exit or a missing output scores
as `error` (T0 false, T1..T5 None). If the candidate writes no .kicad_pro/.kicad_dru next to its output the
input's are placed there; one it does write is compared by integrity like the board.

Output: runs/eval/<id>/<suite>/results.jsonl (one row per board and seed) and summary.json {meta, rows, aggregate}.
CLI: python3 -m eval.run_suite <spec.json> <suite> [--boards id,id] [--skip-gate]   prints one JSON line
     python3 eval/run_suite.py ...  is the same (tools/gpu-run starts scripts, not -m): run from the repo root.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

if not __package__ and sys.path and Path(sys.path[0] or ".").resolve() == Path(__file__).resolve().parent:
    # Run as a script: Python put eval/ first on sys.path; put the repo root there instead, as -m does from it.
    sys.path[0] = str(Path(__file__).resolve().parent.parent)

from eval import budget, compare, metrics  # noqa: E402
from eval.suites import build  # noqa: E402
from eval.widths import NECKS_SUFFIX

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs" / "eval"
PROJECT_EXTS = (".kicad_pro", ".kicad_dru")
# e5 (PROTOCOL §4): dev-v2 is the dev suite that may promote; dev-v1 (suite "dev", whose frozen manifest says
# role "dev") only guards: like smoke, it may reject or be inconclusive (compare.decide promotes on "dev" only).
SUITE_ROLES = {"dev": "guard"}
DETAIL_KEYS = ("required", "unconnected_legal", "error_types", "shorts", "deleted_copper", "stripped_zone_fills",
               "prune_rounds", "capped_types", "copy_similarity", "integrity", "error", "kicad_version",
               "wirelength_mm", "hpwl_mm", "own_checks", "neck_check", "track_width_limit",
               "rule_set", "counted_types", "left_out", "designer_capped", "teardrops",
               "required_joins", "layout", "zone_refill",
               "cap_rerun", "cap_unknown", "cap_counted",  # e9 (R9-R11: KiCad report limits)
               "structure",  # e11 (pcb-nc4l): the structure score, shown, counts for nothing
               "added_zones",  # e11 (pcb-nc4l part 4): the pour rule records (eval/pours.py), boards with an added zone only
               "tidy")  # e12 (pcb-932l): the tidiness numbers against the designer's, shown (eval/tidy.py)


def hardware() -> str:
    cpu = "?"
    try:
        for ln in Path("/proc/cpuinfo").read_text().splitlines():
            if ln.startswith("model name"):
                cpu = ln.split(":", 1)[1].strip()
                break
        mem = int(Path("/proc/meminfo").read_text().split()[1]) // (1024 * 1024)
    except OSError:
        mem = 0
    return f"{cpu}; {os.cpu_count()} threads; {mem} GiB; {platform.system()} {platform.release()}"


def eval_commit() -> str:
    try:
        sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "eval"], cwd=ROOT, capture_output=True,
                               text=True).stdout.strip()
        return sha + ("+dirty" if dirty else "")
    except OSError:
        return "?"


def error_row(reason: str, runtime_s=None) -> dict:
    return {"evaluator": metrics.EVALUATOR, "T0_integrity_ok": False, "T1_shorts": None,
            "T2_legal_completion": None, "T3_drc_errors": None, "T3_all": None, "T4_constraint_violations": None,
            "T5_wl_ratio": None, "T5_vias": None, "T5_runtime_s": runtime_s, "clean_pass": False,
            "flags": ["error"], "detail": {"error": reason}}


def run_command(cmd: list[str], cwd: Path, limit_s: float, log: Path) -> tuple[str, float]:
    """Run with a wall-clock limit; kill the whole process group when it is exceeded."""
    t0 = time.monotonic()
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            rc = p.wait(timeout=limit_s)
            status = "ok" if rc == 0 else f"exit {rc}"
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
            status = "timeout"
    return status, time.monotonic() - t0


def run_one(spec: dict, case: dict, seed: int, budget_s: float, root: Path) -> dict:
    d = root / case["id"] / f"s{seed}"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    src = Path(case["input"])
    if case.get("w1") and not src.with_suffix(NECKS_SUFFIX).is_file():
        from eval import w1_cases

        raise w1_cases.W1Error(f"{case['id']}: a w1 board without its neck file (never scored with the neck check off)")
    if case.get("rs") and not src.with_suffix(metrics.DESIGNER_SUFFIX).is_file():  # e9: tiers() reads it beside src
        raise RuntimeError(f"{case['id']}: a rule-set board without its designer list")
    if case.get("rs") and not src.with_suffix(metrics.connectivity.REQUIRED_SUFFIX).is_file():  # e9 (pcb-h325)
        raise RuntimeError(f"{case['id']}: a rule-set board without its required list")
    inp = d / "input.kicad_pcb"
    shutil.copyfile(src, inp)
    for ext in (*PROJECT_EXTS, NECKS_SUFFIX):  # e8: the neck file travels with the board
        if src.with_suffix(ext).exists():
            shutil.copyfile(src.with_suffix(ext), inp.with_suffix(ext))
    out = d / "routed.kicad_pcb"
    fill = {"input": str(inp), "output": str(out), "budget_s": f"{budget_s:g}", "seed": str(seed)}
    cmd = [str(a).format(**fill) for a in spec["command"]]
    status, wall = run_command(cmd, ROOT / spec.get("cwd", "."), budget_s, d / "candidate.log")
    row = {"board": case["id"], "seed": seed, "status": status, "runtime_s": round(wall, 3),
           "input_sha256": build.sha256(src), "routed_sha256": build.sha256(out) if out.exists() else None}
    tail = [ln for ln in (d / "candidate.log").read_text(errors="replace").splitlines() if ln.startswith("{")]
    row["candidate_info"] = json.loads(tail[-1]) if tail and len(tail[-1]) < 4000 else None
    if status != "ok":
        t = error_row(f"candidate {status}", round(wall, 3))
    elif not out.exists():
        t = error_row("no output board", round(wall, 3))
    else:
        for ext in (*PROJECT_EXTS, NECKS_SUFFIX):
            if src.with_suffix(ext).exists() and not out.with_suffix(ext).exists():
                shutil.copyfile(src.with_suffix(ext), out.with_suffix(ext))
        t = metrics.tiers(src, out, runtime_s=round(wall, 3), reference=case.get("reference"))
    t["detail"] = {k: t["detail"][k] for k in DETAIL_KEYS if k in t["detail"]}
    row["tiers"] = t
    return row


def budget_of(suite: str, manifest: dict) -> dict:
    """The suite's budget: an rs suite's own (e10: dev-v2-rs2, 600 s a board, eval/wide.py), else for an rs or w1
    suite the old manifest's, whose sha256 load() checks, else the manifest's."""
    from eval import rs_cases, w1_cases

    rs = rs_cases.is_rs(manifest)
    if rs:
        old = rs_cases.load(build.manifest_path(suite))[1]  # the old manifest is sha256-checked either way
        return manifest["budget"] if isinstance(manifest.get("budget"), dict) else old["budget"]
    if w1_cases.is_w1(manifest):
        return w1_cases.load(build.manifest_path(suite))[1]["budget"]
    return manifest["budget"]


def run(spec: dict, suite: str, boards=None, skip_gate: bool = False, out_root=None, suite_root=None) -> dict:
    from eval import rs_cases, w1_cases

    suite = rs_cases.resolve(w1_cases.resolve(suite))
    manifest = build.load(suite)
    rs = rs_cases.is_rs(manifest)  # e9: a rule-set suite (old case + rule set + designer list)
    w1 = w1_cases.is_w1(manifest) and not rs
    manifest = {**manifest, "budget": budget_of(suite, manifest)}
    meta = {"candidate": spec["id"], "spec": spec, "suite": manifest["suite"], "suite_version": manifest.get("version"),
            "suite_role": SUITE_ROLES.get(manifest["suite"], manifest.get("role", manifest["suite"])),
            "suite_sha256": build.sha256(build.manifest_path(suite)),
            "evaluator": metrics.EVALUATOR, "eval_commit": eval_commit(), "budget": manifest["budget"],
            "hardware": hardware(), "seeds": spec.get("seeds", [0]), "started": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if not skip_gate:
        from eval import run_canaries

        g = run_canaries.run(ROOT / "runs" / "canaries")
        meta["canary_gate"] = {k: g.get(k) for k in ("total", "flagged", "false_positives")}
        if g.get("flagged") != g.get("total") or g.get("false_positives") or (g.get("total") or 0) < 10:
            raise RuntimeError(f"canary gate failed: {meta['canary_gate']}")
    else:
        meta["canary_gate"] = "skipped (not a countable result)"
    cases = (rs_cases.cases(build.manifest_path(suite), suite_root) if rs  # old case + rule set, under runs/
             else w1_cases.cases(build.manifest_path(suite), suite_root) if w1  # old case + w1 files, under runs/
             else build.materialize(suite, suite_root))
    if boards:
        cases = [c for c in cases if c["id"] in boards]
        meta["subset"] = sorted(boards)
    root = (Path(out_root) if out_root else OUT) / spec["id"] / manifest["suite"]
    root.mkdir(parents=True, exist_ok=True)
    rows = []
    with open(root / "results.jsonl", "w") as f:
        for c in cases:
            for s in meta["seeds"]:
                bb = budget.for_board(manifest["suite"], c["id"])  # e13: the board's own budget, else the suite's
                r = run_one(spec, c, s, bb["route_s"] if bb else float(manifest["budget"]["wall_s_per_board"]), root)
                r["budget_s"] = bb["route_s"] if bb else float(manifest["budget"]["wall_s_per_board"])
                rows.append(r)
                f.write(json.dumps(r) + "\n")
                f.flush()
    kv = {r["tiers"]["detail"].get("kicad_version") for r in rows} - {None}
    meta["kicad_version"] = sorted(kv)[0] if len(kv) == 1 else sorted(kv)
    meta["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    summary = {"meta": meta, "rows": rows, "aggregate": compare.aggregate(rows)}
    (root / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("suite")
    ap.add_argument("--boards", default="")
    ap.add_argument("--skip-gate", action="store_true")
    a = ap.parse_args()
    sp = json.loads(Path(a.spec).read_text())
    s = run(sp, a.suite, [b for b in a.boards.split(",") if b] or None, a.skip_gate)
    print(json.dumps({"candidate": sp["id"], "suite": s["meta"]["suite"], "aggregate": s["aggregate"],
                      "summary": str(OUT / sp["id"] / s["meta"]["suite"] / "summary.json")}))
