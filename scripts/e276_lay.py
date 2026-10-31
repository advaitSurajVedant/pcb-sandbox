"""E276: run ribbon_lay (forced) on the bundle-only boards; print stats. usage: python3 scripts/e276_lay.py [forced|plain]"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
mode = sys.argv[1] if len(sys.argv) > 1 else "forced"
out = ROOT / "runs/builder/e276/_lay"
out.mkdir(parents=True, exist_ok=True)
for pre in ("karabas", "srambo"):
    src = next(p for p in (ROOT / "runs/builder/e270").iterdir() if pre in p.name) / "s0/alone_in.kicad_pcb"
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.ribbon_lay", str(src), str(out / (pre + ".kicad_pcb"))] + (["forced"] if mode == "forced" else []),
                       capture_output=True, text=True, cwd=ROOT)
    try:
        d = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        print(pre, r.stderr[-300:]); continue
    d["standins"] = len(d.get("standins", [])); d.pop("nets", None)
    print(pre, json.dumps(d))
