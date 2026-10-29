"""E200 step 2 launcher: karabas-nano with Router v40 (same flags/env/time as E197's runs: scorer's prepared input and rules,
PCB_E190=1, 6 s per connection), N runs with ribbons (router/escape/e200_ribbons.py) laid first as fixed copper in the input
board (the router reads them as existing wires, the way E197 passes its stubs). Each run in runs/builder/e200/job/ribbons<k>/.
Then autopsy and DRC per run -> runs/builder/e200/compare.json (mean wires-cause opens vs E197's plain arm in
runs/builder/e197/compare.json).
usage: [uv run] python router/escape/e200_launch.py [--runs 3] [--pool 3] [--budget S] [--tag smoke]
Smoke: python router/escape/e200_launch.py --runs 1 --pool 1 --budget 60 --tag smoke
Real job (3 runs side by side, about 6 s x connections = the e14 time, ~1-3 h): tools/gpu-run e200 uv run python router/escape/e200_launch.py"""
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
NAME = "karabas-nano_karabas-nano-revB"
BID = "pcbench__" + NAME
SF = ROOT / "runs/structure-freeze/dev-v2-rs2" / BID
DESIGNER = ROOT / "runs/fixtures" / NAME / "raw.kicad_pcb"
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def one(job):
    k, budget, base = job
    w = base / "job" / f"ribbons{k}"
    w.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (SF / ("input" + ext)).exists():
            shutil.copyfile(SF / ("input" + ext), w / ("input" + ext))
    res = dict(arm="ribbons", run=k, dir=str(w.relative_to(ROOT)), budget_s=int(budget))
    shutil.copyfile(w / "input.kicad_pcb", w / "plain_input.kicad_pcb")
    r = sh(["/usr/bin/python3", "router/escape/e200_ribbons.py", str(w / "plain_input.kicad_pcb"), str(w / "input.kicad_pcb"),
            str(w / "ribbons_raw.json")])
    if r.returncode:
        res["error"] = "ribbons: " + r.stderr[-300:]
        return res
    res["ribbons"] = json.loads(r.stdout.strip().splitlines()[-1])
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(SF / ("input" + ext), w / ("input" + ext))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e200")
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


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 2) if xs else None


def main():
    n = int(arg("--runs", "3"))
    pool = int(arg("--pool", "3"))
    tag = arg("--tag", "")
    base = ROOT / "runs/builder/e200" / tag if tag else ROOT / "runs/builder/e200"
    base.mkdir(parents=True, exist_ok=True)
    from eval import budget
    req = budget.for_board("dev-v2-rs2", BID)["required"]
    b = float(arg("--budget", str(min(14400.0, max(600.0, 6.0 * req)))))
    with ThreadPoolExecutor(pool) as ex:
        runs = list(ex.map(one, [(k, b, base) for k in range(1, n + 1)]))
    wires = [x.get("opens_by_cause", {}).get("wires") for x in runs]
    ctrl = None
    cj = ROOT / "runs/builder/e197/compare.json"
    if cj.exists():
        ctrl = json.loads(cj.read_text()).get("summary", {}).get("plain")
    summ = dict(n=len(runs), opens=mean([x.get("opens") for x in runs]), wires=mean(wires), wires_runs=wires,
                drc_errors=mean([x.get("drc_errors") for x in runs]), shorts=mean([x.get("shorts") for x in runs]),
                control_e197_plain=ctrl,
                go="GO if wires <= half of control wires and opens, shorts, drc_errors do not rise")
    (base / "compare.json").write_text(json.dumps(dict(board=NAME, budget_s=int(b), runs=runs, summary=summ), indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
