"""pcb-vhyw item 0b: icm8 placements (--spread 2 --ic-margin 8) of the 7 pool boards, as place_search.place_with does.
Run in parallel (7 placers), writes runs/builder/margin8/item0.json."""
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import placement  # noqa: E402

OUT = ROOT / "runs/builder/margin8"
PL = ROOT / "runs/builder/pl"
src = json.load(open(ROOT / "runs/builder/pool-confirm2/item0.json"))["boards"]
OUT.mkdir(parents=True, exist_ok=True)
env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
l1 = float(open("/proc/loadavg").read().split()[0])
procs = []
for b in src:
    d = OUT / b / "X-place"
    d.mkdir(parents=True, exist_ok=True)
    out = d / "placed.kicad_pcb"
    cmd = [sys.executable, "-m", "router.place.placer", str(PL / b / "input.kicad_pcb"), str(PL / b / "fixed.json"),
           str(out), "--budget-s", "300", "--channel", "1", "--spread", "2", "--ic-margin", "8"]
    lf = open(d / "placer.log", "w")
    procs.append((b, out, subprocess.Popen(cmd, cwd=ROOT, stdout=lf, stderr=subprocess.STDOUT, env=env,
                                           start_new_session=True), time.time()))
res = {"load1_start": l1, "setting": "icm8 = --spread 2 --ic-margin 8", "boards": {}}
for b, out, p, t0 in procs:
    try:
        rc = p.wait(timeout=max(1, 330 - (time.time() - t0)))
        st = "ok" if rc == 0 else "exit %s" % rc
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        st = "timeout"
    e = {"placer": st, "placer_s": round(time.time() - t0, 1), "I": src[b]["I"], "I_sha": src[b]["I_sha"],
         "S": src[b]["S"], "S_sha": src[b]["S_sha"], "open_a": src[b]["open_a"], "open_b": src[b]["open_b"],
         "s0": src[b]["s0"], "best": src[b]["best"]}
    if st == "ok" and out.is_file():
        e["X"] = str(out.relative_to(ROOT))
        e["X_sha"] = hashlib.sha256(out.read_bytes()).hexdigest()
        r = placement.check(str(PL / b / "input.kicad_pcb"), str(out), str(PL / b / "fixed.json"))
        e["P0_ok"] = bool(r.get("P0_ok"))
        e["P0_reasons"] = [str(x)[:120] for x in r.get("reasons", [])][:2]
        e["placed"] = e["P0_ok"] and e["X_sha"] != e["I_sha"]
        if not e["placed"]:
            e["not_placed_reason"] = "P0 failed" if not e["P0_ok"] else "same sha256 as I"
    else:
        e["placed"] = False
        e["not_placed_reason"] = "placer " + st
    res["boards"][b] = e
res["n_placed"] = sum(1 for e in res["boards"].values() if e["placed"])
json.dump(res, open(OUT / "item0.json", "w"), indent=1)
print(json.dumps({"load1": l1, "n_placed": res["n_placed"],
                  "per": {b[:14]: (e["placed"], e["placer_s"], e.get("not_placed_reason", "")) for b, e in res["boards"].items()}}))
