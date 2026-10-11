"""pcb-bsz step 1: placement trials on motor, each routed by the pin (fr-keepout v21 at f5d8428, 300 s, seed 0).
usage:
  bsz_trials.py place TRIAL [placer flags...]     place motor (or BSZ_BOARD) into runs/builder/placement-v5-motor/TRIAL/,
                                                  P0 (eval.placement), statics, sha256 -> TRIAL/place.json
  bsz_trials.py control                           copy the Referee's stored v4 placed board as trial "control"
  bsz_trials.py route TRIAL:RUN [TRIAL:RUN ...]   route each (at most 4 at a time, CPUs 8-15,24-31), foreground;
                                                  rows appended to runs/builder/placement-v5-motor/routes.jsonl
Pin tree: runs/builder/pin-f5d8428 (git archive of f5d8428 router/)."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOARD = os.environ.get("BSZ_BOARD", "motor-3xdrv8833-hw_ver1")
SRC = ROOT / "data/boards/placement" / BOARD
OUT = ROOT / os.environ.get("BSZ_OUT", "runs/builder/placement-v5-motor")
PIN = ROOT / "runs/builder/pin-f5d8428"
STORED = ROOT / "runs/eval/placement-v4-place-v1-p1/place-v1" / BOARD
CPUS = set(range(8, 16)) | set(range(24, 32))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load():
    return float(open("/proc/loadavg").read().split()[0])


def do_place(trial, flags):
    d = OUT / trial
    d.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    p = subprocess.run(["uv", "run", "python", "-m", "router.place.placer", str(SRC / "input.kicad_pcb"),
                        str(SRC / "fixed.json"), str(d / "placed.kicad_pcb"), "--budget-s", "300"] + flags,
                       capture_output=True, text=True, cwd=ROOT)
    wall = round(time.time() - t0, 1)
    summ = json.loads([x for x in p.stdout.splitlines() if x.startswith("{")][-1])
    rec = dict(trial=trial, flags=" ".join(flags), exit=p.returncode, place_s=summ.get("seconds"), wall_s=wall,
               rung=summ.get("channel"), grid=summ.get("grid"), hpwl_placer=summ.get("hpwl"))
    if p.returncode == 0:
        rec.update(sha=sha(d / "placed.kicad_pcb"), p0=p0(d))
        rec.update(static(d / "placed.kicad_pcb"))
    (d / "place.json").write_text(json.dumps(rec))
    print(json.dumps(rec))


def p0(d):
    r = subprocess.run(["uv", "run", "python", "-m", "eval.placement", str(SRC / "input.kicad_pcb"),
                        str(d / "placed.kicad_pcb"), str(SRC / "fixed.json")], capture_output=True, text=True, cwd=ROOT)
    ln = [x for x in r.stdout.splitlines() if x.startswith("{")]
    return bool(json.loads(ln[-1]).get("P0_ok")) if ln else False


def static(pcb):
    r = subprocess.run([sys.executable, str(ROOT / "scripts/bsz_static.py"), str(pcb), str(SRC / "fixed.json")],
                       capture_output=True, text=True, cwd=ROOT)
    return json.loads(r.stdout.strip().splitlines()[-1])


def do_control():
    d = OUT / "control"
    d.mkdir(parents=True, exist_ok=True)
    for f in ("placed.kicad_pcb", "placed.kicad_pro"):
        shutil.copyfile(STORED / f, d / f)
    rec = dict(trial="control", flags="stored v4 placed board (Referee run)", sha=sha(d / "placed.kicad_pcb"),
               p0=True, **static(d / "placed.kicad_pcb"))
    (d / "place.json").write_text(json.dumps(rec))
    print(json.dumps(rec))


def route_one(trial, run):
    os.sched_setaffinity(0, CPUS)
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(PIN))
    from eval import metrics
    from router.fr_keepout.__main__ import route
    d = OUT / trial / f"route-{run}"
    d.mkdir(parents=True, exist_ok=True)
    for f in ("placed.kicad_pcb", "placed.kicad_pro"):
        shutil.copyfile(OUT / trial / f, d / f.replace("placed", "input"))
    load0 = load()
    t0 = time.monotonic()
    rec: dict = dict(trial=trial, run=run, load=load0)
    try:
        info = route(d / "input.kicad_pcb", d / "out.kicad_pcb", 300.0, 0)
        wall = time.monotonic() - t0
        (d / "info.json").write_text(json.dumps(info, default=str))
        t = metrics.tiers(d / "input.kicad_pcb", d / "out.kicad_pcb", wall)
        det = t["detail"]
        rec.update(wall_s=round(wall, 1), T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T2=round(t["T2_legal_completion"], 4),
                   T3=t["T3_drc_errors"], open=det.get("unconnected_legal"), deleted=det.get("deleted_copper"),
                   fr_unrouted=(info.get("fr_final") or {}).get("unrouted"),
                   legalize_deleted=(info.get("legalize") or {}).get("deleted") if isinstance(info.get("legalize"), dict) else None,
                   load_end=load())
    except Exception as e:  # noqa: BLE001
        rec.update(error=str(e)[:200], wall_s=round(time.monotonic() - t0, 1))
    print("ROW " + json.dumps(rec))


def do_route(items):
    def run(it):
        trial, r = it.split(":")
        p = subprocess.run(["uv", "run", "python", __file__, "route1", trial, r], capture_output=True, text=True, cwd=ROOT)
        ln = [x[4:] for x in p.stdout.splitlines() if x.startswith("ROW ")]
        rec = json.loads(ln[-1]) if ln else dict(trial=trial, run=r, error="noout: " + p.stderr[-200:])
        with open(OUT / "routes.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
        return rec

    if not (PIN / "router/fr_keepout").exists():
        PIN.mkdir(parents=True, exist_ok=True)
        subprocess.run(f"git -C {ROOT} archive f5d8428 router | tar -x -C {PIN}", shell=True, check=True)
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(run, items):
            print(json.dumps({k: r.get(k) for k in ("trial", "run", "wall_s", "T2", "open", "T3", "fr_unrouted", "load", "error")}))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "place":
        do_place(sys.argv[2], sys.argv[3:])
    elif cmd == "control":
        do_control()
    elif cmd == "route":
        do_route(sys.argv[2:])
    elif cmd == "route1":
        route_one(sys.argv[2], sys.argv[3])
