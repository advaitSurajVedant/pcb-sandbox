"""E197 step 2 launcher: karabas-nano with Router v40 (the e180off arm of e143_launch: scorer's prepared input and board rules,
PCB_E190=1, 6 s per connection, v40's flags), N runs with escape stubs laid first as fixed copper (router/escape/e197_stubs.py)
and N plain runs, in one pool; each run in its own work dir runs/builder/e197/job/<arm><k>/ (input.kicad_pcb + .kicad_pro +
.kicad_dru). Then autopsy, DRC and escape numbers per run -> runs/builder/e197/compare.json.
usage: [uv run] python router/escape/e197_launch.py [--runs 3] [--pool 3] [--budget S]   (default budget = the e14 time, 6 s x connections)
Smoke: python router/escape/e197_launch.py --runs 1 --pool 2 --budget 60 --tag smoke   (out runs/builder/e197/smoke/)
The real job: tools/gpu-run e197 uv run python router/escape/e197_launch.py"""
import json
import math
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
    arm, k, budget, base = job
    w = base / "job" / f"{arm}{k}"
    w.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (SF / ("input" + ext)).exists():
            shutil.copyfile(SF / ("input" + ext), w / ("input" + ext))
    res = dict(arm=arm, run=k, dir=str(w.relative_to(ROOT)), budget_s=int(budget))
    if arm == "stubs":
        shutil.copyfile(w / "input.kicad_pcb", w / "plain_input.kicad_pcb")
        r = sh(["/usr/bin/python3", "router/escape/e197_stubs.py", str(w / "plain_input.kicad_pcb"), str(w / "input.kicad_pcb"),
                str(w / "stubs.json"), "--ref", str(DESIGNER)])
        if r.returncode:
            res["error"] = "stubs: " + r.stderr[-300:]
            return res
        res["stubs"] = json.loads(r.stdout.strip().splitlines()[-1])
        for ext in (".kicad_pro", ".kicad_dru"):   # the stub maker copies the rules beside its output only when paths differ
            shutil.copyfile(SF / ("input" + ext), w / ("input" + ext))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e197")
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"),
                            str(int(budget)), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res["exit"] = r.returncode
    routed = w / "routed.kicad_pcb"
    if not routed.exists():
        res["error"] = "no routed board"
        return res
    try:
        log = json.loads((w / "log.json").read_text())
        res["board_rules"] = log.get("board_rules")
        res["minima"] = log.get("minima")
    except Exception as e:  # noqa: BLE001
        res["log_error"] = repr(e)[:100]
    plain = w / "plain_input.kicad_pcb" if arm == "stubs" else w / "input.kicad_pcb"
    a = sh(["uv", "run", "python", "tools/autopsy.py", "board", str(routed), "--input", str(plain), "--designer", str(DESIGNER),
            "--json", str(w / "autopsy.json")])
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
    raw = base / "stubs_raw.json"
    m = sh(["/usr/bin/python3", "scripts/e197_one.py", str(routed), str(raw), str(w / "escape.json")])
    try:
        res.update(json.loads(m.stdout.strip().splitlines()[-1]))
    except Exception as e:  # noqa: BLE001
        res["escape_error"] = repr(e)[:100] + m.stderr[-100:]
    return res


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 2) if xs else None


def main():
    n = int(arg("--runs", "3"))
    pool = int(arg("--pool", "3"))
    tag = arg("--tag", "")
    base = ROOT / "runs/builder/e197" / tag if tag else ROOT / "runs/builder/e197"
    base.mkdir(parents=True, exist_ok=True)
    from eval import budget
    req = budget.for_board("dev-v2-rs2", BID)["required"]
    b = float(arg("--budget", str(min(14400.0, max(600.0, 6.0 * req)))))
    # the stub list for the measures: the stub maker's report on the plain input
    r = sh(["/usr/bin/python3", "router/escape/e197_stubs.py", str(SF / "input.kicad_pcb"), str(base / "stubbed_probe.kicad_pcb"),
            str(base / "stubs_raw.json"), "--ref", str(DESIGNER)])
    if r.returncode:
        sys.exit("stub maker failed: " + r.stderr[-300:])
    jobs = [(arm, k, b, base) for k in range(1, n + 1) for arm in ("stubs", "plain")]
    with ThreadPoolExecutor(pool) as ex:
        runs = list(ex.map(one, jobs))
    summ = {}
    for arm in ("stubs", "plain"):
        rs = [x for x in runs if x["arm"] == arm]
        wires = [x.get("opens_by_cause", {}).get("wires") for x in rs]
        summ[arm] = dict(n=len(rs), opens=mean([x.get("opens") for x in rs]), wires=mean(wires),
                         wires_range=[min([w for w in wires if w is not None], default=None),
                                      max([w for w in wires if w is not None], default=None)],
                         drc_errors=mean([x.get("drc_errors") for x in rs]), shorts=mean([x.get("shorts") for x in rs]),
                         vias_near_long_row_pins=mean([x.get("vias_near_long_row_pins") for x in rs]),
                         length_stubbed_nets_mm=mean([x.get("length_stubbed_nets_mm") for x in rs]),
                         straight_share=mean([x.get("straight_share") for x in rs]))
    ls, lp = summ["stubs"]["length_stubbed_nets_mm"], summ["plain"]["length_stubbed_nets_mm"]
    summ["length_growth"] = round(ls / lp - 1, 3) if ls and lp else None
    out = dict(board=NAME, budget_s=int(b), runs=runs, summary=summ,
               rule="works if mean wires-class opens fall >= 5 and by more than the plain spread, DRC errors and shorts do not rise, stubbed nets grow <= 15%")
    (base / "compare.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
