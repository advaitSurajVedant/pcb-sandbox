"""pcb-80j5 step 2: place 5 boards with --corridor-room off/on (placer 60 s, --required), route each with v21
(f5d8428) 300 s, all in parallel; rows to runs/builder/placement-v9/step2.json as they finish (resume skips done).
Informational. usage: v9_route.py ; internal: --one BOARD 0|1"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "runs/builder/placement-v9"
V21 = R / "runs/builder/v21-f5d8428"
B = ["DasBlinkinput_Das_Blinkinput", "bee-light-measurement-matrix_bee-light-measurement-matrix",
     "fan_controller_fan_controller", "shutter_Shutter_V4", "NRC2016_z80"]
BUDGET = 300
ROWS = OUT / "step2.json"


def one(b, on):
    sys.path.insert(0, str(R))
    from router.place import placer
    import router
    d = R / "data/boards/placement" / b
    req = R / "eval/suites/rs/place-v2-rs" / b / "input.required.json"
    w = OUT / "step2" / (b + ("_on" if on else "_off"))
    w.mkdir(parents=True, exist_ok=True)
    inp = w / "input.kicad_pcb"
    placer.place(str(d / "input.kicad_pcb"), str(d / "fixed.json"), str(inp), budget_s=60,
                 required=str(req), corridor_room=on)
    pro = d / "input.kicad_pro"
    if pro.exists():
        shutil.copyfile(pro, w / "input.kicad_pro")
    for k in [k for k in sys.modules if k.startswith("router.fr_keepout")]:
        del sys.modules[k]  # the placer used the tree's fr_keepout; route with v21's
    router.__path__ = [str(V21 / "router")] + list(router.__path__)
    from eval import metrics
    from router.fr_keepout.__main__ import route
    rec = {"board": b, "on": on, "sha": hashlib.sha1(inp.read_bytes()).hexdigest()[:10]}
    t0 = time.monotonic()
    try:
        route(inp, w / "out.kicad_pcb", BUDGET, 0)
        t = metrics.tiers(inp, w / "out.kicad_pcb", time.monotonic() - t0)
        rec.update(T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T2=t["T2_legal_completion"], T3=t["T3_drc_errors"])
    except Exception as e:
        rec["error"] = str(e)[:200]
    rec["wall_s"] = round(time.monotonic() - t0, 1)
    return rec


def run(a):
    p = subprocess.run([sys.executable, __file__, "--one", a[0], "1" if a[1] else "0"],
                       capture_output=True, text=True, cwd=R)
    ln = [x[4:] for x in p.stdout.splitlines() if x.startswith("ROW ")]
    row = json.loads(ln[-1]) if ln else {"board": a[0], "on": a[1], "error": p.stderr[-200:]}
    rows = json.loads(ROWS.read_text()) if ROWS.exists() else []
    rows.append(row)
    ROWS.write_text(json.dumps(rows, indent=1))
    return row


def main():
    if "--one" in sys.argv:
        i = sys.argv.index("--one")
        print("ROW " + json.dumps(one(sys.argv[i + 1], sys.argv[i + 2] == "1")))
        return
    os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
    if not (V21 / "router/fr_keepout").exists():
        V21.mkdir(parents=True, exist_ok=True)
        subprocess.run("git -C %s archive f5d8428 router | tar -x -C %s" % (R, V21), shell=True, check=True)
    if ROWS.exists():  # drop error rows and duplicates (stray earlier runs), keep the last good row
        good = {(r["board"], r["on"]): r for r in json.loads(ROWS.read_text()) if "error" not in r}
        ROWS.write_text(json.dumps(list(good.values()), indent=1))
    done = {(r["board"], r["on"]) for r in json.loads(ROWS.read_text())} if ROWS.exists() else set()
    todo = [(b, o) for b in B for o in (False, True) if (b, o) not in done]
    with ThreadPoolExecutor(10) as ex:
        list(ex.map(run, todo))


main()
