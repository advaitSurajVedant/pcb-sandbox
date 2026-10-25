"""E108: plain Router v40 (no time shares) with PCB_E105_FR_TIME=1, Freerouting's clock = budget - elapsed - reserve.
usage: e108_launch.py dry|run   dry = clock_cb2, budget 600 (outputs runs/builder/e108/dry); run = Aleste 4956 s, karabas 1839 s.
Writes <out>/summary.json in E102's format (arm "e108")."""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from router import e102_launch as L

BUDGETS = {"Aleste": 4956, "karabas": 1839}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
    names = ["clock_cb2"] if mode == "dry" else ["Aleste", "karabas"]
    outroot = L.ROOT / ("runs/builder/e108/dry" if mode == "dry" else "runs/builder/e108")
    ap = L.autopsy_mod()
    env = dict(os.environ, PCB_STAGES="1", PCB_E105_FR_TIME="1", PCB_E108_NO_REROUTE="1")
    env.pop("DISPLAY", None)
    jobs = []
    for name in names:
        if name == "clock_cb2":
            c = L.DATA / "clock_cb2"
            inp = str(next(iter(sorted(c.glob("unrouted.kicad_pcb"))), None) or next(iter(sorted(c.glob("*.kicad_pcb")))))
            budget = 600
        else:
            inp, budget = str(L.DATA / L.BOARDS[name] / "unrouted.kicad_pcb"), BUDGETS[name]
        d = outroot / "e108" / name
        d.mkdir(parents=True, exist_ok=True)
        p = subprocess.Popen(L.command("off", inp, str(d / "out.kicad_pcb"), budget), cwd=L.ROOT, env=env,
                             stdout=open(d / "run.log", "w"), stderr=subprocess.STDOUT)
        jobs.append(dict(arm="e108", board=name, d=d, inp=inp, budget=budget, p=p, t0=time.monotonic(), killed=False, secs=None))
    while any(j["secs"] is None for j in jobs):
        time.sleep(5)
        for j in jobs:
            if j["secs"] is None:
                if j["p"].poll() is not None:
                    j["secs"] = round(time.monotonic() - j["t0"])
                elif time.monotonic() - j["t0"] > j["budget"] + L.WALL_EXTRA_S:
                    j["p"].kill()
                    j["killed"] = True
                    j["secs"] = round(time.monotonic() - j["t0"])
    rows = [L.measure(ap, j["arm"], j["board"], j["d"], j["inp"], j["budget"], j["secs"], j["p"].returncode, j["killed"]) for j in jobs]
    (outroot / "summary.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(r["arm"], r["board"], "opens", r.get("opens"), "s", r["seconds"], "end", r["end"], "shorts", r.get("shorts"),
              "clr", r.get("clearance"), "stages", len(r.get("stages", [])))


if __name__ == "__main__":
    main()
