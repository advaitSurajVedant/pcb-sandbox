"""Offline gate for pick check (pcb-q9b90): does the record variant's placement, made with --copper-contact
(repair off), have the record sha? Placement only, no routing. One JSON line per board+mode."""
import json, glob, os, sys, time
from pathlib import Path
sys.path.insert(0, ".")
from router.search import place_search as ps

R = "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2/"
VAR = {"spread3": (3.0, ()), "spread0": (0.0, ()), "icm4": (2.0, ("--ic-margin", "4"))}
out_dir = Path(os.environ.get("TMPDIR", "/tmp")) / "pick_gate"
out_dir.mkdir(exist_ok=True)
names = sys.argv[1:]
for b in names:
    d = glob.glob(R + b + "*")[0]
    pl = Path(d) / "place"
    j = json.loads((pl / "placer.log").read_text().splitlines()[0])
    var = j["returned"]
    sp, ex = VAR[var]
    for mode, cc in (("plain", ()), ("cc", ("--copper-contact",))):
        o = out_dir / f"{b}-{mode}.kicad_pcb"
        t = time.time()
        ok = ps.place_with(pl / "input.kicad_pcb", pl / "fixed.json", o, sp, out_dir / f"{b}-{mode}.log",
                           extra=(*ex, *cc))
        print(json.dumps({"board": b, "variant": var, "mode": mode, "ok": ok,
                          "sha": ps.sha(o) if ok else None, "record_sha": j["out_sha"],
                          "same": ok and ps.sha(o) == j["out_sha"], "s": round(time.time() - t, 1)}), flush=True)
