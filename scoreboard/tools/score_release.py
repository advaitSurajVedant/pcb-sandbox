"""Score one candidate version on one suite under the release evaluator (playbook score-candidate-release, steps 2-6).

Usage, from the main tree M (smoke takes about 16 min: start it with Bash run_in_background, then wait):
  uv run python scoreboard/tools/score_release.py --spec router/candidates/fr-keepout.json --suite smoke \
      --candidate-version 4 --router-commit 60a3d61 [--release-commit 1e396ba] [--stem S] [--notes N] [--dry-run]
  --notes is read at the report step (after the suite run): pass it on the first run to avoid a --report-only job.
  ... --report-only --notes runs/referee/<id>-notes.md     rerun only the report (adds notes) on the copied run
  ... --skip-run                                         reuse runs/wt/<evaluator> whose suite run already finished
Steps: preflight; worktree at the release commit; router/ restored at the router commit and checked byte for byte;
eval.run_suite and eval.baselines.publish inside the worktree; an older main-tree run moved to
runs/eval/<id>/<suite>-<its router commit> (+ -prev-<UTC> when that name is taken); run copied to the main tree;
baseline copied to the main tree as scoreboard/baselines/<id>-v<N>-<sv>.json, and over the unversioned <id>-<sv>.json only when baseline_rule.py says
replace (best countable run, never a reject; pcb-r6i); report_candidate.py;
"<id>@v<N> <router commit>" appended to scoreboard/evaluated.txt (ADR-0004); worktree removed.
Without --router-commit the newest router/ commit whose spec has "version": N is used (ADR-0004).
Logs: runs/logs/score_release-<id>-v<N>-<suite>-<step>.log. Prints one JSON summary line; exit 1 on a failed step
(the worktree is removed when nothing ran in it, kept otherwise).
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

MAIN = Path(__file__).resolve().parents[2]
TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from check_router_pin import check as pin_check  # noqa: E402

EVALUATED = MAIN / "scoreboard/evaluated.txt"


class Fail(Exception):
    def __init__(self, step, msg, log=None):
        super().__init__(msg)
        self.step, self.msg, self.log = step, msg, log


def git(*args, cwd=MAIN, check=True):
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise Fail("git", f"git {' '.join(args)}: {r.stderr.strip()[-300:]}")
    return r.stdout.strip() if r.returncode == 0 else None


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def show_json(commit, path):
    out = git("show", f"{commit}:{path}", check=False)
    return json.loads(out) if out else None


def evaluated_keys():
    if not EVALUATED.exists():
        return {}
    return {ln.split()[0]: ln for ln in EVALUATED.read_text().splitlines() if ln.strip()}


def evaluated_problem(listed, line):
    """ADR-0004 keeps one evaluated.txt line per version, but a version is scored on several suites (e2: dev and
    smoke). A version already listed with this router commit may be scored on another suite (the versioned baseline
    check refuses the same suite twice); listed with another commit, it may not. Returns the problem or None."""
    if listed is None or listed == line:
        return None
    return f"evaluated.txt has '{listed}', not '{line}'"


def append_evaluated(path, key, line):
    """Append line unless the version is already listed with it (another suite); returns "appended" or "listed"."""
    path = Path(path)
    txt = path.read_text() if path.exists() else ""
    listed = {ln.split()[0]: ln for ln in txt.splitlines() if ln.strip()}.get(key)
    if listed == line:
        return "listed"
    if listed is not None:
        raise Fail("append", f"evaluated.txt has '{listed}', not '{line}'")
    path.write_text(txt + ("" if not txt or txt.endswith("\n") else "\n") + line + "\n")
    return "appended"


def resolve_router_commit(spec_rel, version):
    """Newest commit touching router/ whose spec has "version" == version (ADR-0004)."""
    for c in (git("log", "--format=%h", "--", "router") or "").split():
        s = show_json(c, spec_rel)
        if s and s.get("version") == version:
            return c
    return None


def tail(log, n=5):
    try:
        return Path(log).read_text(errors="replace").splitlines()[-n:]
    except OSError:
        return []


def run_logged(step, cmd, cwd, log, env=None):
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "w") as f:
        r = subprocess.run(cmd, cwd=cwd, stdout=f, stderr=subprocess.STDOUT, env=env)
    if r.returncode != 0:
        raise Fail(step, f"exit {r.returncode}: " + " | ".join(tail(log)), str(log.relative_to(MAIN)))
    return Path(log).read_text(errors="replace")


def old_run_tag(summary):
    """Router commit of the report published from this summary; else 'unscored-<started>'."""
    s = sha(summary)
    for p in sorted((MAIN / "scoreboard/reports").glob("*.json")):
        try:
            d = json.loads(p.read_text())
        except ValueError:
            continue
        if isinstance(d, dict) and (d.get("published") or {}).get("summary_sha256") == s and d.get("router_commit"):
            return d["router_commit"]
    started = (json.loads(Path(summary).read_text()).get("meta") or {}).get("started") or "unknown"
    return "unscored-" + started.replace(":", "").replace("-", "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--spec", required=True, help="spec path relative to the repo root (router/candidates/<id>.json)")
    ap.add_argument("--suite", required=True, help="suite name for eval.run_suite (smoke, dev)")
    ap.add_argument("--candidate-version", type=int, required=True, help="N in <id>@v<N> (ADR-0004)")
    ap.add_argument("--router-commit", help="router/ commit to pin (default: newest whose spec has version N)")
    ap.add_argument("--release-commit", default="1e396ba", help="worktree commit: release + RELEASES (e1: 1e396ba)")
    ap.add_argument("--worktree", help="worktree path (default runs/wt/<evaluator>, e1 -> runs/wt/e1)")
    ap.add_argument("--stem", help="report stem (default <finished date>-<suite_version>-<id>-v<N>)")
    ap.add_argument("--notes", help="notes file for report_candidate.py (text, one note per paragraph)")
    ap.add_argument("--run", help="report-only: candidate summary.json (default runs/eval/<id>/<suite>/summary.json)")
    ap.add_argument("--out-dir", help="report-only: report directory (default scoreboard/reports)")
    ap.add_argument("--check", help="report-only: existing report json to compare with (report_candidate --check)")
    ap.add_argument("--report-only", action="store_true", help="only rerun the report on the main-tree run")
    ap.add_argument("--skip-run", action="store_true", help="the worktree exists and its suite run finished")
    ap.add_argument("--dry-run", action="store_true", help="print the plan and the preflight result, run nothing")
    a = ap.parse_args(argv)

    t0 = time.time()
    n = a.candidate_version
    spec_rel = a.spec
    rel_c = git("rev-parse", "--short=7", f"{a.release_commit}^{{commit}}")
    evaluator = (git("show", f"{rel_c}:eval/VERSION") or "").strip() or "release"
    manifest = show_json(rel_c, f"eval/suites/{a.suite}.json") or {}
    sv = manifest.get("version") or a.suite
    suite_dir = manifest.get("suite") or a.suite
    rc = a.router_commit or resolve_router_commit(spec_rel, n)
    problems = []
    if rc is None:
        problems.append(f'no router/ commit has {spec_rel} "version": {n}; pass --router-commit')
        rc = "<router commit>"
    else:
        rc = git("rev-parse", "--short=7", f"{rc}^{{commit}}") or rc
    spec = show_json(rc, spec_rel) if not rc.startswith("<") else None
    if spec is None and not rc.startswith("<"):
        problems.append(f"{spec_rel} does not exist at {rc}")
    cid = (spec or {}).get("id") or Path(spec_rel).stem
    sv_note = "pinned by commit (spec has no version field)"
    if spec is not None and "version" in spec:
        sv_note = f'spec "version": {spec["version"]}'
        if spec["version"] != n:
            problems.append(f'spec at {rc} has "version": {spec["version"]}, not {n}')
    key = f"{cid}@v{n}"
    line = f"{key} {rc}"
    wt_rel = a.worktree or f"runs/wt/{evaluator}"
    wt = MAIN / wt_rel
    m_run = MAIN / "runs/eval" / cid / suite_dir
    wt_run = wt / "runs/eval" / cid / suite_dir
    base_name = f"{cid}-{sv}.json"
    vbase = MAIN / "scoreboard/baselines" / f"{cid}-v{n}-{sv}.json"  # every scored version keeps its own copy
    ubase = MAIN / "scoreboard/baselines" / base_name  # best countable run (baseline_rule.py), not the latest
    stem = a.stem or f"<finished date>-{sv}-{cid}-v{n}"
    logp = lambda step: MAIN / "runs/logs" / f"score_release-{cid}-v{n}-{a.suite}-{step}.log"  # noqa: E731
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}  # uv run in the worktree uses its own .venv
    report_args = ["--spec", spec_rel, "--suite", a.suite, "--eval-root", wt_rel, "--router-commit", rc]

    if a.report_only:
        if wt.exists():
            problems.append(f"{wt_rel} exists (remove it or finish that run first)")
        if not (MAIN / (a.run or m_run.relative_to(MAIN) / "summary.json")).exists():
            problems.append(f"no main-tree run {a.run or m_run.relative_to(MAIN) / 'summary.json'}")
        if key in evaluated_keys() and evaluated_keys()[key] != line:
            problems.append(f"evaluated.txt has '{evaluated_keys()[key]}', not '{line}'")
    else:
        p = evaluated_problem(evaluated_keys().get(key), line)
        if p:
            problems.append(p)
        if a.skip_run:
            if not (wt_run / "summary.json").exists():
                problems.append(f"--skip-run: {wt_rel}/runs/eval/{cid}/{suite_dir}/summary.json missing")
        elif wt.exists():
            problems.append(f"{wt_rel} already exists (an unfinished run? use --skip-run or remove it)")
        if a.stem and (MAIN / "scoreboard/reports" / f"{a.stem}.json").exists():
            problems.append(f"report scoreboard/reports/{a.stem}.json already exists")
        if vbase.exists() and not a.skip_run:
            problems.append(f"{vbase.relative_to(MAIN)} already exists")
    if a.notes and not (MAIN / a.notes).is_file():
        problems.append(f"--notes {a.notes} does not exist (it is read at the report step; write it before launch)")
    if (MAIN / "runs/eval" / cid / f"{suite_dir}").exists() and not a.report_only:
        old = m_run / "summary.json"
        old_note = (f"now present, tag {old_run_tag(old)}" if old.exists() else "now present, no summary.json")
    else:
        old_note = "now absent"

    # (name, display, action) in playbook order; action None = display only
    steps = []
    add = lambda name, disp, fn=None: steps.append((name, disp, fn))  # noqa: E731
    state = {}

    def s_add():
        git("worktree", "add", "--detach", str(wt), rel_c)

    def s_restore():
        git("-C", str(wt), "restore", f"--source={rc}", "--worktree", "--", "router")

    def s_eval_clean():
        out = git("-C", str(wt), "status", "--porcelain", "--", "eval")
        if out:
            raise Fail("eval_clean", f"worktree eval/ differs from {rel_c}: {out[:200]}")

    def s_pin():
        state["pin"] = pin_check(wt, rc)
        if state["pin"]["mismatch"] or state["pin"]["extra"]:
            raise Fail("pin", f"router/ not pinned to {rc}: {state['pin']}")

    def s_run():
        state["run_started"] = True
        t = time.time()
        run_logged("run_suite", ["uv", "run", "python", "-m", "eval.run_suite", spec_rel, a.suite], wt,
                   logp("run_suite"), env)
        state["run_s"] = round(time.time() - t)

    def s_meta():
        state["run_started"] = True
        meta = json.loads((wt_run / "summary.json").read_text())["meta"]
        if meta.get("spec") != spec:
            raise Fail("meta", f"run meta spec differs from {spec_rel} at {rc}")
        g = meta.get("canary_gate")
        if not isinstance(g, dict) or g.get("flagged") != g.get("total") or g.get("false_positives"):
            raise Fail("meta", f"canary gate not passed: {g}")
        state["meta"] = meta

    def s_publish():
        out = run_logged("publish", ["uv", "run", "python", "-m", "eval.baselines.publish",
                                     str(wt_run.relative_to(wt) / "summary.json")], wt, logp("publish"), env)
        state["publish"] = json.loads(out.strip().splitlines()[-1]).get("status")

    def s_move_old():
        if not m_run.exists():
            return
        old = m_run / "summary.json"
        if old.exists() and sha(old) == sha(wt_run / "summary.json"):
            state["copied_before"] = True  # --skip-run after an earlier copy of this same run
            return
        dest = m_run.with_name(f"{suite_dir}-{old_run_tag(old) if old.exists() else 'partial'}")
        if dest.exists():  # e.g. an e3 rescore of a router commit whose e2 run already took the name (pcb-zwy)
            dest = dest.with_name(f"{dest.name}-prev-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}")
        if dest.exists():
            raise Fail("move_old", f"{dest.relative_to(MAIN)} already exists")
        m_run.rename(dest)
        state["moved_old"] = str(dest.relative_to(MAIN))

    def s_copy_run():
        if not state.get("copied_before"):
            shutil.copytree(wt_run, m_run)

    def s_copy_base():
        src = wt / "scoreboard/baselines" / base_name
        if vbase.exists() and sha(vbase) != sha(src):
            raise Fail("copy_base", f"{vbase.relative_to(MAIN)} exists and differs from {wt_rel} {base_name}")
        shutil.copy2(src, vbase)

    def s_baseline():
        out = run_logged("baseline", ["uv", "run", "python", str(TOOLS / "baseline_rule.py"), "--new",
                                      str(vbase.relative_to(MAIN)), "--old", str(ubase.relative_to(MAIN)),
                                      "--eval-root", wt_rel, "--evaluator", evaluator], MAIN, logp("baseline"))
        r = json.loads(out.strip().splitlines()[-1])
        if r["action"] == "replace":
            shutil.copy2(vbase, ubase)
        state["baseline"] = {"versioned": str(vbase.relative_to(MAIN)), "unversioned": str(ubase.relative_to(MAIN)),
                             "action": r["action"], "reason": r["reason"],
                             "decision_vs_incumbent": (r.get("decision") or {}).get("decision")}

    def s_report():
        st = a.stem
        if st is None:
            meta = state.get("meta") or json.loads(Path(MAIN / (a.run or m_run / "summary.json")).read_text())["meta"]
            st = f"{(meta.get('finished') or '')[:10]}-{meta.get('suite_version') or sv}-{cid}-v{n}"
        args = report_args + ["--stem", st] + (["--notes", a.notes] if a.notes else [])
        args += ["--run", a.run] if a.run else []
        args += ["--out-dir", a.out_dir] if a.out_dir else []
        args += ["--check", a.check] if a.check else []
        out = run_logged("report", ["uv", "run", "python", str(TOOLS / "report_candidate.py"), *args], MAIN,
                         logp("report"))
        state["report"] = json.loads(out.strip().splitlines()[-1])

    def s_append():
        state["evaluated_append"] = append_evaluated(EVALUATED, key, line)
        state["evaluated_line"] = line

    def s_remove():
        git("worktree", "remove", "--force", str(wt))
        git("worktree", "prune")
        state["worktree_removed"] = True

    pre = (f"preflight: scoreboard/evaluated.txt has no {key}; {spec_rel} at {rc}: {sv_note}; {wt_rel} absent"
           + (f"; report {a.stem}.json free" if a.stem else ""))
    rep = (f"uv run python scoreboard/tools/report_candidate.py {' '.join(report_args)} --stem {stem}"
           + (f" --notes {a.notes}" if a.notes else ""))
    if a.report_only:
        rep += (f" --run {a.run}" if a.run else "") + (f" --out-dir {a.out_dir}" if a.out_dir else "")
        rep += f" --check {a.check}" if a.check else ""
        add("preflight", f"preflight: {wt_rel} absent; main-tree run present; evaluated.txt line '{line}' if listed")
        add("worktree", f"git worktree add --detach {wt_rel} {rel_c}  (eval/ only; the report imports it)", s_add)
        add("eval_clean", f"git -C {wt_rel} status --porcelain -- eval  (must print nothing)", s_eval_clean)
        add("report", rep, s_report)
        add("remove", f"git worktree remove --force {wt_rel} && git worktree prune", s_remove)
    else:
        add("preflight", pre)
        if not a.skip_run:
            add("worktree", f"git worktree add --detach {wt_rel} {rel_c}", s_add)
            add("restore", f"git -C {wt_rel} restore --source={rc} --worktree -- router", s_restore)
        add("eval_clean", f"git -C {wt_rel} status --porcelain -- eval  (must print nothing)", s_eval_clean)
        add("pin", f"python3 scoreboard/tools/check_router_pin.py {wt_rel} {rc}  (mismatch [] and extra [])", s_pin)
        if not a.skip_run:
            add("run_suite", f"cd {wt_rel} && uv run python -m eval.run_suite {spec_rel} {a.suite}  "
                f"(log {logp('run_suite').relative_to(MAIN)})", s_run)
        add("meta", f"check run meta: spec equals {spec_rel} at {rc}; canary gate all flagged", s_meta)
        add("publish", f"cd {wt_rel} && uv run python -m eval.baselines.publish "
            f"runs/eval/{cid}/{suite_dir}/summary.json", s_publish)
        add("move_old", f"mv runs/eval/{cid}/{suite_dir} runs/eval/{cid}/{suite_dir}-<its router commit>  "
            f"(only if present; {old_note}; if that name is taken: ...-<tag>-prev-<UTC>)", s_move_old)
        add("copy_run", f"cp -r {wt_rel}/runs/eval/{cid}/{suite_dir} runs/eval/{cid}/  (main tree)", s_copy_run)
        add("copy_base", f"cp {wt_rel}/scoreboard/baselines/{base_name} {vbase.relative_to(MAIN)}  (main tree, "
            f"versioned)", s_copy_base)
        add("baseline", f"uv run python scoreboard/tools/baseline_rule.py --new {vbase.relative_to(MAIN)} --old "
            f"{ubase.relative_to(MAIN)} --eval-root {wt_rel}; cp over {ubase.relative_to(MAIN)} only on replace "
            f"(best countable run; a reject or a tie keeps the incumbent)", s_baseline)
        add("report", rep, s_report)
        add("append", f"append '{line}' to scoreboard/evaluated.txt  (main tree)", s_append)
        add("remove", f"git worktree remove --force {wt_rel} && git worktree prune", s_remove)

    if a.dry_run:
        for i, (_, disp, _) in enumerate(steps, 1):
            print(f"{i}. {disp}")
        print(json.dumps({"dry_run": True, "preflight_problems": problems}))
        return 0

    summary = {"mode": "report-only" if a.report_only else ("skip-run" if a.skip_run else "full"), "id": key,
               "router_commit": rc, "release_commit": rel_c, "worktree": wt_rel}
    try:
        if problems:
            raise Fail("preflight", "; ".join(problems))
        for name, _, fn in steps:
            if fn is not None:
                state["step"] = name
                fn()
    except Fail as e:
        summary |= {"ok": False, "failed_step": e.step if e.step != "git" else state.get("step", "git"),
                    "error": e.msg, "log": e.log}
        if wt.exists() and not state.get("run_started") and not a.skip_run and e.step != "preflight":
            git("worktree", "remove", "--force", str(wt), check=False)
            git("worktree", "prune", check=False)
            summary["worktree"] = f"{wt_rel} removed (nothing ran in it)"
        elif wt.exists():
            summary["worktree"] = f"{wt_rel} kept"
        print(json.dumps(summary))
        return 1
    r = state.get("report") or {}
    # report_candidate compares the run meta with the main-tree spec file; when an older version is pinned that
    # differs by design, so check the run meta against the pinned spec instead and say which one held.
    spec_w = "spec file differs from the spec recorded in the run meta (report uses the run meta)"
    if spec_w in (r.get("warnings") or []):
        run_p = MAIN / (a.run or m_run / "summary.json")
        meta_spec = json.loads(Path(run_p).read_text())["meta"].get("spec")
        if meta_spec == spec:
            r["warnings"] = [w for w in r["warnings"] if w != spec_w]
            summary["spec_note"] = (f"main-tree {spec_rel} differs from the pinned spec at {rc}; the run meta "
                                    f"equals the pinned spec (the .md still lists the report_candidate warning)")
    summary |= {"ok": True, "status": r.get("status"), "countable": r.get("status") == evaluator,
                "decision": r.get("decision"), "reason": r.get("reason"), "wlt_champ": r.get("wlt_champ"),
                "vs_ref": r.get("vs_ref"), "rows_equal": r.get("rows_equal"), "warnings": r.get("warnings"),
                "out": r.get("out"), "pin": state.get("pin"), "publish_status": state.get("publish"),
                "baseline": state.get("baseline"),
                "moved_old": state.get("moved_old"), "evaluated_line": state.get("evaluated_line"),
                "run_s": state.get("run_s"), "worktree_removed": state.get("worktree_removed", False),
                "total_s": round(time.time() - t0)}
    if "check" in r:
        summary["check"] = r["check"]
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
