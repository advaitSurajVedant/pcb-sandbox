"""Board-subset runs on the w1 suites of release e8 (the lead's ruling on F1, PLAN c20261014-164658, pcb-2kal).

  uv run python scoreboard/tools/e8_subset_runs.py PLAN [--dry-run]

Why: eval/jobs/aa_runs.py checks a run's "boards" against eval/suites/<suite>.json, which the w1 suites do not have
(their manifests are eval/suites/w1/<suite>/<suite>.json), so it refuses every subset of dev-v2-w1 or dev-v1-w1. An
eval/ edit would be a new release; this runner sits outside eval/ instead. Needed for S8's "noisy boards twice" of
v21's bar and for the ONE confirmation re-run of a candidate's changed boards (program.md, Gain rules).

Plan JSON = the aa_runs plan form plus two keys:
  {"name", "release_commit", "worktree", "cpus", "record", "cfg": "<e8_dev_waves cfg>", "readings": "<jsonl>",
   "runs": [{"spec", "suite", "router_commit", "boards": [<board id>, ...]}, ...]}
Rules (each refusal = exit 1 and no worktree, no routing):
  1. every run names a non-empty "boards" list without repeats; every board is in the w1 manifest READ AT THE RELEASE
     COMMIT (git show <release>:eval/suites/w1/<suite>/<suite>.json); a full run goes through aa_runs.py instead;
  2. aa_runs.preflight on the plan with "boards" taken out (specs, ids unique per suite, targets free, worktree
     absent, release VERSION, router commits known); the run folder = the manifest's "suite" field;
  3. release_commit = the cfg's; every router commit is in the cfg's trees.json (so the archive check covers it);
  4. pre and post reading = e8_dev_waves.tree_checks() with this file and its test added to the status list; a run
     starts only when the pre reading is clean, the post reading must be clean and every run "done" with exactly its
     boards (aa_runs.one_run checks rows and meta "subset"; this file checks the record again).
Per run the work is aa_runs.one_run (router pinned, eval/ clean, run_suite with the full canary gate, meta checked,
run copied to runs/eval/<id>/<suite>/). --dry-run: rules 1-3 and a tree reading that is printed, not stored.
Not part of the scored evaluator. Prints one JSON line.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
from eval.jobs import aa_runs as AA  # noqa: E402
import e8_dev_waves as W  # noqa: E402

SELF = ("scoreboard/tools/e8_subset_runs.py", "scoreboard/tests/test_e8_subset_runs.py")


def w1_path(suite: str) -> str:
    return f"eval/suites/w1/{suite}/{suite}.json"


def w1_manifest(release: str, suite: str, git_fn=AA.git) -> dict | None:
    out = git_fn("show", f"{release}:{w1_path(suite)}", check=False)
    return json.loads(out) if out else None


def boards_problem(boards, known: set[str]) -> str | None:
    if not isinstance(boards, list) or not boards or len(set(map(str, boards))) != len(boards):
        return "boards must be a non-empty list without repeats (a full run goes through aa_runs.py)"
    unknown = sorted(str(b) for b in boards if not isinstance(b, str) or "," in b or b not in known)
    return f"{len(unknown)} boards are not in the w1 suite, e.g. {unknown[:3]}" if unknown else None


def plan_problems(plan: dict, cfg: dict, trees: dict, git_fn=AA.git, preflight=AA.preflight) -> tuple[list, list]:
    """Rules 1-3: problems (empty = ok) and the resolved runs (aa_runs form, boards kept)."""
    probs, rel = [], plan["release_commit"]
    if str(rel) != str(cfg["release_commit"]):
        probs.append(f"release_commit {rel} is not the cfg's {cfg['release_commit']}")
    stripped = {**plan, "runs": [{k: v for k, v in r.items() if k != "boards"} for r in plan["runs"]]}
    pre_probs, resolved = preflight(stripped)
    probs += pre_probs
    out = []
    for r, res in zip(plan["runs"], resolved):
        m = w1_manifest(rel, r["suite"], git_fn)
        if m is None:
            probs.append(f"{r['suite']}: no {w1_path(r['suite'])} at {rel}")
            continue
        sd = m.get("suite") or r["suite"]
        if sd != res["suite_dir"]:
            probs.append(f"{r['suite']}: run folder {res['suite_dir']} is not the manifest's suite {sd}")
        bp = boards_problem(r.get("boards"), {b["id"] for b in m.get("boards", [])})
        if bp:
            probs.append(f"{res['id']} on {r['suite']}: {bp}")
        if r["router_commit"] not in trees.get("router", {}):
            probs.append(f"router commit {r['router_commit']} is not in trees.json")
        out.append({**res, "boards": r.get("boards")})
    return probs, out


def tree_reading(cfg: dict, trees: dict, git_fn=W.git, e8_read=None) -> dict:
    """e8_dev_waves.tree_checks with SELF added to its status list."""
    def g(*a):
        return git_fn(*a, *SELF) if a[:1] == ("status",) else git_fn(*a)
    return W.tree_checks(cfg, trees, git_fn=g, **({"e8_read": e8_read} if e8_read else {}))


def rows_problems(runs: list[dict], record: dict) -> list[str]:
    by = {(r.get("id"), r.get("suite")): r for r in record.get("runs", [])}
    why = []
    for r in runs:
        got = by.get((r["id"], r["suite"]), {})
        if got.get("status") != "done" or got.get("rows") != len(r["boards"]) \
                or sorted(got.get("boards") or []) != sorted(r["boards"]):
            why.append(f"{r['id']} {r['suite']} {got.get('status', 'missing')} rows {got.get('rows')}")
    return why


def append(path: Path, reading: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(reading) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("plan")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    plan = AA.load_plan(ROOT / a.plan)
    cfg = json.loads(W.path_of(plan["cfg"]).read_text())
    trees = json.loads((W.out_dir(cfg) / "trees.json").read_text())
    probs, runs = plan_problems(plan, cfg, trees)
    t = tree_reading(cfg, trees)
    out = {"name": plan["name"], "release_commit": plan["release_commit"], "problems": probs,
           "runs": [f"{r['id']} {r['suite']} @{r['router_commit']} [{len(r['boards'] or [])} boards]" for r in runs],
           "tree_ok": t["tree_ok"], "tree_why": t["tree_why"][:5]}
    if probs or a.dry_run:
        print(json.dumps({**out, "dry_run": a.dry_run}))
        return 1 if probs else 0
    readings = ROOT / plan["readings"]
    append(readings, {"label": "pre", "name": plan["name"], **t, **W.stamp()})
    if not t["tree_ok"]:
        print(json.dumps({**out, "pre": "FAILED"}))
        return 1
    want = set(plan.get("cpus") or []) & os.sched_getaffinity(0)
    if want:
        os.sched_setaffinity(0, want)
    rel_full = AA.git("rev-parse", f"{plan['release_commit']}^{{commit}}")
    version = AA.git("show", f"{rel_full}:eval/VERSION").split()[0]
    wt, record_p = ROOT / plan["worktree"], ROOT / plan["record"]
    record = {"name": plan["name"], "release_commit": rel_full, "evaluator": version, "runner": SELF[0],
              "affinity": sorted(os.sched_getaffinity(0)), "pinned": bool(want), "runs": []}
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    AA.git("worktree", "add", "--detach", str(wt), rel_full)
    failed = 0
    for r in runs:
        try:
            rec = AA.one_run(r, wt, rel_full, version, env)
        except Exception as e:  # record and go on, as aa_runs does
            rec = {"spec": r["spec"], "id": r["id"], "suite": r["suite"], "status": "failed", "error": str(e)[:500]}
            failed += 1
        record["runs"].append(rec)
        record_p.parent.mkdir(parents=True, exist_ok=True)
        record_p.write_text(json.dumps(record, indent=1))
    if not failed:
        AA.git("worktree", "remove", "--force", str(wt))
        AA.git("worktree", "prune")
    t2 = tree_reading(cfg, trees)
    why = t2["tree_why"] + rows_problems(runs, record)
    append(readings, {"label": "post", "name": plan["name"], **t2, "rows_why": why, "ok": not why, **W.stamp()})
    print(json.dumps({**out, "failed": failed, "post": "ok" if not why else "SET ASIDE", "why": why[:5]}))
    return 0 if not why else 1


if __name__ == "__main__":
    sys.exit(main())
