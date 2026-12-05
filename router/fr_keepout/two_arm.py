"""Two-arm wrapper core (E567), shared by new entry points. Same behaviour as v73/v74 (arm A = v71, arm B = v72 via cost 25, DRC pick,
fewer unconnected wins, tie -> A, an arm with a short is unpickable), plus:
- each arm's own info (its stdout's last JSON line) in e565.A.info / e565.B.info;
- both arms' stdout/stderr/info and boards kept in <output dir>/arms/<A|B>/ before the work dir is deleted;
- runtime_s is when each arm really ended (polled), not when the wrapper got to wait for it;
- PCB_STAGES snapshots of the picked arm are copied to <output dir>/stages (both arms inherit PCB_STAGES).
Not changed: via costs, arms, pick rule, budgets."""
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
ARM_ENV = {"A": {}, "B": {"PCB_E143_VIA": "25"}}


def margin_s(budget):
    return min(max(0.05 * budget, 300.0), 0.25 * budget)


def last_json(text):
    for ln in reversed((text or "").strip().splitlines()):
        try:
            return json.loads(ln)
        except Exception:
            continue
    return None


def score_arm(inp, out, tag="two_arm"):
    from eval import drc
    if not Path(out).is_file():
        return None
    try:
        s = drc.run(out, rules_from=inp, timeout=600.0)
    except Exception as e:
        print(f"[{tag}] DRC failed on {out}: {e}", file=sys.stderr, flush=True)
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


def run(inp, out, budget, seed, rest, tag="two_arm", extra_env=None, mods=None, scorer=None):
    mods = mods or MODS
    scorer = scorer or score_arm
    t0 = time.time()
    arm_budget = max(budget - margin_s(budget), 0.5 * budget)
    work = Path(tempfile.mkdtemp(prefix=tag + "_", dir=os.environ.get("TMPDIR") or None))
    procs = {}
    for arm, mod in mods.items():
        d = work / arm
        d.mkdir()
        o = d / Path(out).name
        env = dict(os.environ)
        env.pop("PCB_E143_VIA", None)
        env.update(extra_env or {})
        env.update(ARM_ENV[arm])
        cmd = [sys.executable, "-m", mod, inp, str(o), str(arm_budget), str(seed), *rest]
        f = open(d / "stdout.txt", "w")
        e = open(d / "stderr.txt", "w")
        procs[arm] = [subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=f, stderr=e), o, [f, e], time.time(), None]
    deadline = t0 + arm_budget + 0.5 * margin_s(budget)
    while any(v[4] is None for v in procs.values()):
        for v in procs.values():
            if v[4] is None and v[0].poll() is not None:
                v[4] = round(time.time() - v[3], 1)
        if time.time() > deadline:
            for v in procs.values():
                if v[4] is None:
                    v[0].kill()
                    v[0].wait()
                    v[1].unlink(missing_ok=True)
                    v[4] = round(time.time() - v[3], 1)
            break
        time.sleep(0.2)
    for v in procs.values():
        for f in v[2]:
            f.close()
    t_pick = time.time()
    scores = {arm: (scorer(inp, v[1]) if v[0].returncode == 0 else None) for arm, v in procs.items()}
    chosen = pick(scores["A"], scores["B"])
    keep = Path(out).parent / "arms"
    infos = {}
    for arm, v in procs.items():
        d = v[1].parent
        kd = keep / arm
        kd.mkdir(parents=True, exist_ok=True)
        for n in ("stdout.txt", "stderr.txt"):
            shutil.copyfile(d / n, kd / n)
        if v[1].is_file():
            shutil.copyfile(v[1], kd / ("arm_%s.kicad_pcb" % arm))
        infos[arm] = last_json((d / "stdout.txt").read_text()) or {}
        (kd / "info.json").write_text(json.dumps(infos[arm]))
    if not any(v[1].is_file() for v in procs.values()):
        print(json.dumps({"error": "both arms failed", "rc": {arm: v[0].returncode for arm, v in procs.items()}}), flush=True)
        shutil.rmtree(work, ignore_errors=True)
        sys.exit(1)
    if not procs[chosen][1].is_file():
        chosen = "B" if chosen == "A" else "A"
    shutil.copyfile(procs[chosen][1], out)
    sd = procs[chosen][1].parent / "stages"
    if sd.is_dir():
        shutil.copytree(sd, Path(out).parent / "stages", dirs_exist_ok=True)
    info = dict(infos[chosen])
    e565: dict = {arm: {**(scores[arm] or {}), "runtime_s": procs[arm][4], "rc": procs[arm][0].returncode, "info": infos[arm]} for arm in procs}
    e565.update({"picked": chosen, "pick_s": round(time.time() - t_pick, 1), "arm_budget_s": round(arm_budget, 1), "kept": str(keep)})
    if extra_env:
        e565["extra_env"] = dict(extra_env)
    info["e565"] = e565
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(info), flush=True)
    return info
