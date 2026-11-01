"""E303 step 2 launcher (NOT run in step 1): srambo, lane-ribbon all, E303_ROOM=1 (lanes that wall in a neighbouring pad are left
out of the fixed set), E299_FIXALL=1, ONE Freerouting pass (no rollback rounds, no second pass), PCB_STAGES=1.
Out: runs/builder/e303/srambo/ (routed.kicad_pcb, stages/, walled_pads.json under fr-work/, run.json). Prints one JSON row:
unconnected, drc, shorts, lanes kept/dropped, route_s.
usage: e303_launch.py [--dry]"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
BID, BUDGET = "pcbench__srambo_1_srambo_1", 752
OUT = ROOT / "runs/builder/e303/srambo"
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
# same as e299b_launch minus E298_ROLLBACK / E298_ROUND2 / E299_ESCALATE / E299_SITE (one pass only)
ENV = dict(os.environ, E295_CAP="1", E295_TIGHT="1", E299_FIXALL="1", E303_ROOM="1",
           PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1")


def main():
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(OUT / "input.kicad_pcb"), str(OUT / "routed.kicad_pcb"), str(BUDGET), "0"]
    cmd += FLAGS + ["--lane-ribbon", "all", "--lane-keep"]
    if "--dry" in sys.argv:
        print("E303_ROOM=1 E299_FIXALL=1", " ".join(cmd[4:]))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = FR / BID / ("input" + ext)
        if s.exists():
            shutil.copy(s, OUT / ("input" + ext))
    t0 = time.time()
    p = subprocess.run(cmd, cwd=ROOT, env=ENV, stdout=open(OUT / "log.json", "w"), stderr=open(OUT / "err.log", "w"))
    r = dict(board="srambo", exit=p.returncode, route_s=round(time.time() - t0, 1))
    if (OUT / "routed.kicad_pcb").exists():
        dj = OUT / "drc.json"
        subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--severity-error", "--format", "json", "-o", str(dj),
                        str(OUT / "routed.kicad_pcb")], capture_output=True)
        try:
            j = json.loads(dj.read_text())
            v = j["violations"]
            r.update(drc=len(v), unconnected=len(j.get("unconnected_items", [])),
                     shorts=sum(1 for x in v if "short" in x.get("type", "")))
        except Exception as e:  # noqa: BLE001
            r["drc_error"] = str(e)[:80]
    try:
        rep = json.loads((OUT / "fr-work/walled_pads.json").read_text())
        r["lanes_dropped"] = len(rep["dropped"])
        r["lanes_kept"] = rep["lanes"] - len(rep["dropped"])
    except Exception:  # noqa: BLE001
        pass
    (OUT / "run.json").write_text(json.dumps(r))
    print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
