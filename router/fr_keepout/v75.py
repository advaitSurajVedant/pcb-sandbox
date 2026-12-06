"""fr-keepout-v75 entry point (E579: v74 + PCB_E579_FANOUT=1 for both arms: Freerouting fanout on in every call)
v74 text follows. (E565): v71 run as two arms at the same time, then a pick after routing.
Arm A = v71 (via cost 50), arm B = v72 (PCB_E143_VIA=25). Two processes, separate work dirs, each gets the board's budget minus
a pick margin (max(5%, 300 s), capped at 25% of the budget for small boards). Pick: KiCad DRC on both outputs with the
input's own rules (eval.drc, rules_from=input); an arm with a short is unpickable; fewer unconnected wins; tie -> arm A.
A crashed/timed-out arm is unpickable; both bad -> arm A. Prints one JSON line (the picked arm's, plus candidate_info e565).
CLI = fr_keepout's: python -m router.fr_keepout.v73 <input> <output> <budget_s> <seed> [flags...]"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODS = {"A": "router.fr_keepout.v71", "B": "router.fr_keepout.v72"}


def margin_s(budget):
    return min(max(0.05 * budget, 300.0), 0.25 * budget)


def _last_json(text):
    for ln in reversed((text or "").strip().splitlines()):
        try:
            return json.loads(ln)
        except Exception:
            continue
    return None


def score_arm(inp, out):
    """{"shorts","opens","errors"} of an arm's output, or None when it has no loadable board."""
    from eval import drc
    if not Path(out).is_file():
        return None
    try:
        s = drc.run(out, rules_from=inp, timeout=600.0)
    except Exception as e:
        print(f"[v75] DRC failed on {out}: {e}", file=sys.stderr, flush=True)
        return None
    return {"shorts": s["shorts"], "opens": s["unconnected"], "errors": s["errors"]}


def pick(a, b):
    good = lambda x: x is not None and x["shorts"] == 0
    if good(a) and good(b):
        return "B" if b["opens"] < a["opens"] else "A"
    if good(a):
        return "A"
    if good(b):
        return "B"
    return "A"


def main():
    inp, out, budget = sys.argv[1], sys.argv[2], float(sys.argv[3])
    seed = sys.argv[4] if len(sys.argv) > 4 else "0"
    rest = sys.argv[5:]
    t0 = time.time()
    arm_budget = max(budget - margin_s(budget), 0.5 * budget)
    work = Path(tempfile.mkdtemp(prefix="v75_", dir=os.environ.get("TMPDIR") or None))
    procs = {}
    hole_clr = {}
    for arm, mod in MODS.items():
        d = work / arm
        d.mkdir()
        o = d / Path(out).name
        env = dict(os.environ)
        env["PCB_E571_HOLE_CLR"] = "1"
        env["PCB_E579_FANOUT"] = "1"
        hole_clr[arm] = int(env["PCB_E571_HOLE_CLR"])
        if arm == "A":
            env.pop("PCB_E143_VIA", None)
        else:
            env["PCB_E143_VIA"] = "25"
            env["PCB_STAGES"] = "0"
        cmd = [sys.executable, "-m", mod, inp, str(o), str(arm_budget), seed, *rest]
        f = open(d / "stdout.txt", "w")
        e = open(d / "stderr.txt", "w")
        procs[arm] = (subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=f, stderr=e), o, [f, e], time.time())
    ends = {}
    for arm, (p, o, fs, ts) in procs.items():
        try:
            p.wait(timeout=max(arm_budget + 0.5 * margin_s(budget) - (time.time() - t0), 1.0))
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            o.unlink(missing_ok=True)
        for f in fs:
            f.close()
        ends[arm] = round(time.time() - ts, 1)
    t_pick = time.time()
    scores = {arm: (score_arm(inp, o) if p.returncode == 0 else None) for arm, (p, o, fs, ts) in procs.items()}
    chosen = pick(scores["A"], scores["B"])
    if not procs[chosen][1].is_file():
        chosen = "B" if chosen == "A" else "A"
    shutil.copyfile(procs[chosen][1], out)
    if chosen == "A" and os.environ.get("PCB_STAGES") == "1":
        sd = procs["A"][1].parent / "stages"
        if sd.is_dir():
            shutil.copytree(sd, Path(out).parent / "stages", dirs_exist_ok=True)
    info = _last_json((work / chosen / "stdout.txt").read_text()) or {}
    info["e565"] = {"A": {**(scores["A"] or {}), "runtime_s": ends["A"], "rc": procs["A"][0].returncode, "e571_hole_clr": hole_clr["A"], "e579_fanout": 1},
                    "B": {**(scores["B"] or {}), "runtime_s": ends["B"], "rc": procs["B"][0].returncode, "e571_hole_clr": hole_clr["B"], "e579_fanout": 1},
                    "picked": chosen, "pick_s": round(time.time() - t_pick, 1), "arm_budget_s": round(arm_budget, 1)}
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    main()
