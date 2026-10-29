"""E202 step 2 launcher: karabas-nano, Router v40 unchanged (same flags/env/time plan as E200/E197), N runs on the scorer's input plus
E200's ribbons written as ORDINARY UNLOCKED tracks (router/escape/e202_movable.py), so the router may move or rip them up.
Per run (runs/builder/e202/job/movable<k>/): opens, autopsy causes, shorts, DRC by type, groups still side by side at the end
(of 19), length on group nets. Summary beside E197's plain control -> runs/builder/e202/compare.json (last stdout line = summary).
usage: python router/escape/e202_launch.py [--runs 3] [--pool 3] [--budget S] [--tag smoke] [--dry]
--dry: builds the merged board of each run and checks it (wire types), stops before routing.
Real job: tools/gpu-run e202 uv run python router/escape/e202_launch.py"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e200_launch as L  # noqa: E402
import e202_movable as M  # noqa: E402

ROOT, SF, FLAGS, DESIGNER, NAME, BID = L.ROOT, L.SF, L.FLAGS, L.DESIGNER, L.NAME, L.BID
sh, arg, mean = L.sh, L.arg, L.mean


def side_by_side(routed, groups_json):
    """-> (groups still side by side of N, length mm on group nets). Side by side = every net of the group on one layer, no via."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    au = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(au)
    gs = [g for row in json.loads(Path(groups_json).read_text())["rows"] for g in row["groups"] if g.get("laid")]
    b = au.parse_board(str(routed))
    one = au._one_layer_nets(b)
    gnets = {n for g in gs for n in g["nets"]}
    length = sum(math.hypot(t[2] - t[0], t[3] - t[1]) for t in b["tracks"] if b["nets"][t[6]] in gnets)
    return sum(1 for g in gs if all(n in one for n in g["nets"])), len(gs), round(length, 1)


def one(job):
    k, budget, base, dry = job
    w = base / "job" / f"movable{k}"
    w.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (SF / ("input" + ext)).exists():
            shutil.copyfile(SF / ("input" + ext), w / ("plain_input" + ext))
    res = dict(arm="movable", run=k, dir=str(w.relative_to(ROOT)), budget_s=int(budget))
    out, line = M.build(w / "plain_input.kicad_pcb", w / "merge")
    shutil.copyfile(out, w / "input.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(SF / ("input" + ext), w / ("input" + ext))
    res["ribbons"] = json.loads(line)
    res["locked_tracks"] = len(re.findall(r"\(locked", (w / "input.kicad_pcb").read_text()))
    if dry:
        res["dry"] = True
        return res
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e202")
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
                            str(int(budget)), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res["exit"] = r.returncode
    routed = w / "routed.kicad_pcb"
    if not routed.exists():
        res["error"] = "no routed board"
        return res
    a = sh(["uv", "run", "python", "tools/autopsy.py", "board", str(routed), "--input", str(w / "plain_input.kicad_pcb"),
            "--designer", str(DESIGNER), "--json", str(w / "autopsy.json")])
    try:
        au = json.loads((w / "autopsy.json").read_text())
        res["opens"] = au["opens"]
        res["opens_by_cause"] = dict(Counter(o["class"] for o in au["list"]))
        res["vias"] = len(au["vias"]) if isinstance(au.get("vias"), list) else au.get("vias")
    except Exception as e:  # noqa: BLE001
        res["autopsy_error"] = repr(e)[:150] + a.stderr[-150:]
    try:
        res["groups_side_by_side_end"], res["groups"], res["length_mm_group_nets"] = side_by_side(routed, w / "merge" / "groups.json")
    except Exception as e:  # noqa: BLE001
        res["sbs_error"] = repr(e)[:150]
    d = sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(w / "drc.json"),
            str(routed)], timeout=900)
    try:
        c = Counter(v["type"] for v in json.loads((w / "drc.json").read_text())["violations"])
        res["drc_errors"] = sum(c.values())
        res["shorts"] = c.get("shorting_items", 0)
        res["drc_types"] = dict(c)
    except Exception as e:  # noqa: BLE001
        res["drc_error"] = repr(e)[:150] + d.stderr[-100:]
    return res


def main():
    n, pool, tag, dry = int(arg("--runs", "3")), int(arg("--pool", "3")), arg("--tag", ""), "--dry" in sys.argv
    base = ROOT / "runs/builder/e202" / tag if tag else ROOT / "runs/builder/e202"
    base.mkdir(parents=True, exist_ok=True)
    from eval import budget
    req = budget.for_board("dev-v2-rs2", BID)["required"]
    b = float(arg("--budget", str(min(14400.0, max(600.0, 6.0 * req)))))
    with ThreadPoolExecutor(pool) as ex:
        runs = list(ex.map(one, [(k, b, base, dry) for k in range(1, n + 1)]))
    cause = lambda c: [x.get("opens_by_cause", {}).get(c) for x in runs]  # noqa: E731
    ctrl = None
    cj = ROOT / "runs/builder/e197/compare.json"
    if cj.exists():
        ctrl = json.loads(cj.read_text()).get("summary", {}).get("plain")
    summ = dict(n=len(runs), dry=dry, opens=mean([x.get("opens") for x in runs]), wires=mean(cause("wires")), via=mean(cause("via")),
                free=mean(cause("free")), walled=mean(cause("walled")),
                drc_errors_runs=[x.get("drc_errors") for x in runs], shorts_runs=[x.get("shorts") for x in runs],
                drc_types_runs=[x.get("drc_types") for x in runs],
                groups_side_by_side_end=[x.get("groups_side_by_side_end") for x in runs], of=19,
                length_group_nets=[x.get("length_mm_group_nets") for x in runs], control_e197_plain=ctrl,
                go="GO if wires<=7.3 and opens<=22.0 and via<=7.0 and shorts 0 and DRC<=200 no new type in every run")
    (base / "compare.json").write_text(json.dumps(dict(board=NAME, budget_s=int(b), runs=runs, summary=summ), indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
