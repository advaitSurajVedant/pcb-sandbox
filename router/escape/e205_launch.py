"""E205 launcher: karabas-nano, Router v40 unchanged except Freerouting's scoring options, passed through E143's switches
(router/fr_keepout/e143_settings.py: PCB_E143_VIA = via cost, PCB_E143_DIR = cost of a track against its layer's direction).
v40 as it runs today: via cost 50 (Freerouting default), against-direction cost 2.5 (default); layers alternate top
horizontal / bottom vertical, which already matches the designer's dominant split (runs/builder/e205/dirs.json); the
per-layer direction cannot be set in Freerouting 2.4.1, so the lever is the against-direction cost (10, as E143's dir10).
Arm A = via 25 + dir 10; arm B = via 50 (v40's) + dir 10. 2 runs per arm, pool 4, scorer's input/rules, e14 time plan.
Writes runs/builder/e205/arms.json (last stdout line = summary). usage:
  python router/escape/e205_launch.py [--runs 2] [--pool 4] [--budget S] [--tag smoke] [--arms A,B] [--dry]
Dry check (foreground): python router/escape/e205_launch.py --runs 1 --pool 1 --budget 120 --arms A --tag dry
Real job: tools/gpu-run e205 uv run python router/escape/e205_launch.py"""
import json
import math
import os
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e200_launch as L  # noqa: E402

ROOT, SF, FLAGS, DESIGNER, NAME, BID = L.ROOT, L.SF, L.FLAGS, L.DESIGNER, L.NAME, L.BID
sh, arg, mean = L.sh, L.arg, L.mean
ARMS = {"A": {"PCB_E143_VIA": "25", "PCB_E143_DIR": "10"}, "B": {"PCB_E143_VIA": "50", "PCB_E143_DIR": "10"}}
DESIGNER_REF = dict(vias=555, track_mm=9922)


def dir_shares(routed):
    import importlib.util
    sp = importlib.util.spec_from_file_location("e205_dirs", ROOT / "router/escape/e205_dirs.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    au = m.load_autopsy()
    return m.shares(au, routed)


def one(job):
    arm, k, budget, base, dry = job
    w = base / "job" / f"{arm}{k}"
    w.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copyfile(SF / ("input" + ext), w / ("input" + ext))
    res = dict(arm=arm, run=k, dir=str(w.relative_to(ROOT)), budget_s=int(budget), settings=ARMS[arm])
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e205", **ARMS[arm])
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
                            str(int(budget)), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res["exit"] = r.returncode
    try:
        res["reached_freerouting"] = [x for x in (w / "log.json").read_text().split('"') if "via_costs" in x or "undesired" in x][:4]
        res["e143_info"] = json.loads((w / "log.json").read_text().strip().splitlines()[-1]).get("e143")
    except Exception as e:  # noqa: BLE001
        res["log_error"] = repr(e)[:120]
    routed = w / "routed.kicad_pcb"
    if not routed.exists():
        res["error"] = "no routed board"
        return res
    sh(["uv", "run", "python", "tools/autopsy.py", "board", str(routed), "--input", str(SF / "input.kicad_pcb"),
        "--designer", str(DESIGNER), "--json", str(w / "autopsy.json")])
    try:
        au = json.loads((w / "autopsy.json").read_text())
        res["opens"] = au["opens"]
        res["opens_by_cause"] = dict(Counter(o["class"] for o in au["list"]))
    except Exception as e:  # noqa: BLE001
        res["autopsy_error"] = repr(e)[:150]
    try:
        s, nv, mm = dir_shares(routed)
        res["vias"], res["track_mm"], res["layer_shares"] = nv, mm, s
    except Exception as e:  # noqa: BLE001
        res["shares_error"] = repr(e)[:150]
    sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(w / "drc.json"),
        str(routed)], timeout=900)
    try:
        c = Counter(v["type"] for v in json.loads((w / "drc.json").read_text())["violations"])
        res["drc_errors"], res["shorts"], res["drc_types"] = sum(c.values()), c.get("shorting_items", 0), dict(c)
    except Exception as e:  # noqa: BLE001
        res["drc_error"] = repr(e)[:150]
    return res


def main():
    n, pool, tag, dry = int(arg("--runs", "2")), int(arg("--pool", "4")), arg("--tag", ""), "--dry" in sys.argv
    arms = arg("--arms", "A,B").split(",")
    base = ROOT / "runs/builder/e205" / tag if tag else ROOT / "runs/builder/e205"
    base.mkdir(parents=True, exist_ok=True)
    from eval import budget
    req = budget.for_board("dev-v2-rs2", BID)["required"]
    b = float(arg("--budget", str(min(14400.0, max(600.0, 6.0 * req)))))
    with ThreadPoolExecutor(pool) as ex:
        runs = list(ex.map(one, [(a, k, b, base, dry) for a in arms for k in range(1, n + 1)]))
    summ = dict(n=len(runs), budget_s=int(b), designer=DESIGNER_REF, control_v40="22.0 opens mean (e14)", arms={})
    for a in arms:
        rs = [r for r in runs if r["arm"] == a]
        cause = lambda c: mean([r.get("opens_by_cause", {}).get(c, 0) for r in rs])  # noqa: E731
        o, wi = mean([r.get("opens") for r in rs]), cause("wires")
        ok = all((r.get("shorts") == 0 and (r.get("drc_errors") or 0) <= 200) for r in rs)
        summ["arms"][a] = dict(settings=ARMS[a], opens=o, wires=wi, via=cause("via"), free=cause("free"), walled=cause("walled"),
                               vias=[r.get("vias") for r in rs], track_mm=[r.get("track_mm") for r in rs],
                               drc_runs=[r.get("drc_errors") for r in rs], shorts_runs=[r.get("shorts") for r in rs],
                               drc_types_runs=[r.get("drc_types") for r in rs], layer_shares=[r.get("layer_shares") for r in rs],
                               GO=bool(o is not None and wi is not None and o <= 16.5 and wi <= 10 and ok))
    summ["go_rule"] = "GO per arm if mean opens<=16.5 and mean wires-cause<=10 and shorts 0 and DRC<=200, no new type in both runs"
    (base / "arms.json").write_text(json.dumps(dict(board=NAME, runs=runs, summary=summ), indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
