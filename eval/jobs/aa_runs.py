"""Batch of repeat suite runs (A/A noise runs, pcb-2mc) in one release worktree, as one tools/gpu-run job.

  tools/gpu-run <name> uv run python eval/jobs/aa_runs.py runs/referee/e5-aa/job1.json [--dry-run]

Plan JSON: {"name", "release_commit", "worktree", "cpus": [ints], "record": "<path>",
            "runs": [{"spec": "<path>", "suite": "<eval/suites name>", "router_commit": "<sha>"}, ...]}
Each run has its own spec id (two runs of one id would overwrite runs/eval/<id>/<suite>/).
A run may name "boards": [<board id>, ...] (the one re-run of changed boards, program.md Gain rules): they go to
run_suite as --boards, the run meta then carries "subset", and the run must return exactly those boards.
Steps: preflight (specs exist, ids unique per suite, targets free, worktree absent, release VERSION); pin this
process to `cpus` (every child inherits it: uv, run_suite, router, Freerouting java, kicad-cli); git worktree add
--detach at the release commit; per run, in plan order: router/ replaced by router/ at its router commit and checked
byte for byte (scoreboard/tools/check_router_pin.py), eval/ clean, eval/jobs/cpu_wrap.py copied to
runs/aa-tools/cpu_wrap.py, the spec copied in, `uv run python -m eval.run_suite <spec> <suite>` (full canary gate),
meta checked (evaluator = release VERSION, eval_commit = release commit, gate passed), the run copied to the main
tree runs/eval/<id>/<suite>/, and the record file rewritten (wall, CPU time of the run_suite tree, load averages,
affinity). The worktree is removed at the end when every run passed. Prints one JSON line; exit 1 if a run failed.
Not part of the scored evaluator: it only orchestrates eval.run_suite of the release commit.
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path

MAIN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MAIN / "scoreboard" / "tools"))
WRAP_SRC = MAIN / "eval" / "jobs" / "cpu_wrap.py"
WRAP_DST = Path("runs/aa-tools/cpu_wrap.py")


def git(*args, cwd=MAIN, check=True) -> str:
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()[-300:]}")
    return r.stdout.strip()


def load_plan(path: Path) -> dict:
    plan = json.loads(path.read_text())
    for k in ("name", "release_commit", "worktree", "runs", "record"):
        if k not in plan:
            raise ValueError(f"plan has no {k}")
    return plan


def suite_dir(release: str, suite: str) -> str:
    out = git("show", f"{release}:eval/suites/{suite}.json", check=False)
    return (json.loads(out).get("suite") if out else None) or suite


def suite_boards(release: str, suite: str) -> set[str]:
    out = git("show", f"{release}:eval/suites/{suite}.json", check=False)
    out = out or git("show", f"{release}:eval/suites/rs/{suite}/{suite}.json", check=False)
    return {b["id"] for b in json.loads(out).get("boards", [])} if out else set()


def boards_problem(release: str, suite: str, boards) -> str | None:
    """Why a run's "boards" value cannot be used (None = ok)."""
    if not isinstance(boards, list) or not boards or len(set(boards)) != len(boards):
        return "boards must be a non-empty list without repeats"
    known = suite_boards(release, suite)
    unknown = sorted(b for b in boards if not isinstance(b, str) or "," in b or b not in known)
    return f"{len(unknown)} boards are not in the suite, e.g. {unknown[:3]}" if unknown else None


def preflight(plan: dict) -> tuple[list[str], list[dict]]:
    """Problems (empty = ok) and the resolved runs."""
    problems, resolved, seen = [], [], set()
    rel = plan["release_commit"]
    if not git("cat-file", "-t", f"{rel}^{{commit}}", check=False):
        problems.append(f"release commit {rel} unknown")
        return problems, resolved
    version = (git("show", f"{rel}:eval/VERSION", check=False) or "").split()
    if not version:
        problems.append(f"{rel} has no eval/VERSION")
    if (MAIN / plan["worktree"]).exists():
        problems.append(f"{plan['worktree']} exists")
    for r in plan["runs"]:
        sp = MAIN / r["spec"]
        if not sp.is_file():
            problems.append(f"spec {r['spec']} missing")
            continue
        spec = json.loads(sp.read_text())
        sd = suite_dir(rel, r["suite"])
        key = (spec["id"], sd)
        if key in seen:
            problems.append(f"two runs of {spec['id']} on {sd} (the second would overwrite the first)")
        seen.add(key)
        dest = MAIN / "runs" / "eval" / spec["id"] / sd
        if dest.exists():
            problems.append(f"{dest.relative_to(MAIN)} exists")
        if not git("cat-file", "-t", f"{r['router_commit']}^{{commit}}", check=False):
            problems.append(f"router commit {r['router_commit']} unknown")
        if r.get("boards") is not None:
            bp = boards_problem(rel, r["suite"], r["boards"])
            if bp:
                problems.append(f"{spec['id']} on {sd}: {bp}")
        resolved.append({**r, "id": spec["id"], "suite_dir": sd, "dest": str(dest.relative_to(MAIN))})
    return problems, resolved


def cpu_s(ru) -> float:
    return ru.ru_utime + ru.ru_stime


def one_run(r: dict, wt: Path, rel_full: str, version: str, env: dict) -> dict:
    from check_router_pin import check as pin_check

    rec = {"spec": r["spec"], "id": r["id"], "suite": r["suite"], "router_commit": r["router_commit"],
           "dest": r["dest"], "status": "started", "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
           "load_start": [round(x, 2) for x in os.getloadavg()]}
    shutil.rmtree(wt / "router", ignore_errors=True)
    git("-C", str(wt), "restore", f"--source={r['router_commit']}", "--worktree", "--", "router")
    pin = pin_check(wt, r["router_commit"])
    if pin["mismatch"] or pin["extra"]:
        raise RuntimeError(f"router/ not pinned to {r['router_commit']}: {pin}")
    if git("-C", str(wt), "status", "--porcelain", "--", "eval"):
        raise RuntimeError("worktree eval/ differs from the release commit")
    (wt / WRAP_DST).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(WRAP_SRC, wt / WRAP_DST)
    spec_wt = wt / r["spec"]
    spec_wt.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(MAIN / r["spec"], spec_wt)
    log = MAIN / "runs" / "logs" / f"aa_runs-{r['id']}-{r['suite']}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    before = cpu_s(resource.getrusage(resource.RUSAGE_CHILDREN))
    t0 = time.monotonic()
    boards = r.get("boards")
    cmd = ["uv", "run", "python", "-m", "eval.run_suite", r["spec"], r["suite"]]
    if boards:
        cmd += ["--boards", ",".join(boards)]
        rec["boards"] = list(boards)
    with open(log, "w") as f:
        rc = subprocess.run(cmd, cwd=wt, stdout=f, stderr=subprocess.STDOUT, env=env).returncode
    rec.update({"rc": rc, "wall_s": round(time.monotonic() - t0, 1),
                "cpu_s": round(cpu_s(resource.getrusage(resource.RUSAGE_CHILDREN)) - before, 1),
                "load_end": [round(x, 2) for x in os.getloadavg()], "log": str(log.relative_to(MAIN)),
                "finished": time.strftime("%Y-%m-%dT%H:%M:%S")})
    if rc != 0:
        raise RuntimeError(f"run_suite exit {rc} (log {rec['log']})")
    src = wt / "runs" / "eval" / r["id"] / r["suite_dir"]
    meta = json.loads((src / "summary.json").read_text())["meta"]
    g = meta.get("canary_gate")
    if meta.get("evaluator") != version or meta.get("eval_commit") != rel_full:
        raise RuntimeError(f"meta evaluator {meta.get('evaluator')} commit {meta.get('eval_commit')}")
    if not isinstance(g, dict) or g.get("flagged") != g.get("total") or g.get("false_positives"):
        raise RuntimeError(f"canary gate not passed: {g}")
    rows = json.loads((src / "summary.json").read_text())["rows"]
    rec["rows"] = len(rows)
    if boards and (sorted(x["board"] for x in rows) != sorted(boards) or meta.get("subset") != sorted(boards)):
        raise RuntimeError(f"the run did not return exactly the {len(boards)} boards asked for")
    if not boards and meta.get("subset"):
        raise RuntimeError("a full run came back with a board subset in its meta")
    rec["censored"] = sorted(x["board"] for x in rows if x.get("status") == "timeout")
    shutil.copytree(src, MAIN / r["dest"])
    rec["status"] = "done"
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("plan")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    plan = load_plan(MAIN / a.plan)
    problems, runs = preflight(plan)
    out = {"name": plan["name"], "release_commit": plan["release_commit"], "worktree": plan["worktree"],
           "runs": [f"{r['id']} {r['suite']} @{r['router_commit']}"
                    + (f" [{len(r['boards'])} boards]" if r.get("boards") else "") for r in runs],
           "problems": problems}
    if problems or a.dry_run:
        print(json.dumps(out))
        return 1 if problems else 0
    want = set(plan.get("cpus") or []) & os.sched_getaffinity(0)
    if want:
        os.sched_setaffinity(0, want)
    rel_full = git("rev-parse", f"{plan['release_commit']}^{{commit}}")
    version = git("show", f"{rel_full}:eval/VERSION").split()[0]
    wt = MAIN / plan["worktree"]
    record_p = MAIN / plan["record"]
    record = {"name": plan["name"], "release_commit": rel_full, "evaluator": version,
              "affinity": sorted(os.sched_getaffinity(0)), "pinned": bool(want), "runs": []}
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    git("worktree", "add", "--detach", str(wt), rel_full)
    failed = 0
    for r in runs:
        try:
            rec = one_run(r, wt, rel_full, version, env)
        except Exception as e:  # record and go on: the next run may still count
            rec = {"spec": r["spec"], "id": r["id"], "suite": r["suite"], "status": "failed", "error": str(e)[:500]}
            failed += 1
        record["runs"].append(rec)
        record_p.parent.mkdir(parents=True, exist_ok=True)
        record_p.write_text(json.dumps(record, indent=1))
    if not failed:
        git("worktree", "remove", "--force", str(wt))
        git("worktree", "prune")
    out.update({"failed": failed, "record": plan["record"], "worktree_removed": not failed})
    print(json.dumps(out))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
