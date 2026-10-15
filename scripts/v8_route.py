"""pcb-ffau step 2: place 3 boards flag off/on, route each with v21 (f5d8428) 300 s in parallel. Informational.
usage: v8_route.py  (whole run -> runs/builder/placement-v8/step2.json); internal: --one BOARD 0|1"""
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
OUT = R / "runs/builder/placement-v8"
V21 = R / "runs/builder/v21-f5d8428"
B = ["bee-light-measurement-matrix_bee-light-measurement-matrix", "fan_controller_fan_controller",
     "iCE40-IO_ICE40-IO_Rev_A"]
BUDGET = 300


def one(b, on):
    sys.path.insert(0, str(R))
    from router.place import placer
    import router
    router.__path__ = [str(V21 / "router")] + list(router.__path__)  # fr_keepout from v21; placer already loaded from the tree
    from eval import metrics
    from router.fr_keepout.__main__ import route
    d = R / "data/boards/placement" / b
    w = OUT / "step2" / (b + ("_on" if on else "_off"))
    w.mkdir(parents=True, exist_ok=True)
    inp = w / "input.kicad_pcb"
    placer.place(str(d / "input.kicad_pcb"), str(d / "fixed.json"), str(inp), budget_s=60, slot_swap=on)
    pro = d / "input.kicad_pro"
    if pro.exists():
        shutil.copyfile(pro, w / "input.kicad_pro")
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
    return json.loads(ln[-1]) if ln else {"board": a[0], "on": a[1], "error": p.stderr[-200:]}


def main():
    if "--one" in sys.argv:
        i = sys.argv.index("--one")
        print("ROW " + json.dumps(one(sys.argv[i + 1], sys.argv[i + 2] == "1")))
        return
    os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
    if not (V21 / "router/fr_keepout").exists():
        V21.mkdir(parents=True, exist_ok=True)
        subprocess.run("git -C %s archive f5d8428 router | tar -x -C %s" % (R, V21), shell=True, check=True)
    with ThreadPoolExecutor(6) as ex:
        rows = list(ex.map(run, [(b, o) for b in B for o in (False, True)]))
    (OUT / "step2.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(json.dumps(r))


main()
