"""E274: run ribbon_lay on the 3 boards' alone_in; print stats (informational). usage: python3 scripts/e274_lay.py"""
import json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "runs/builder/e274"
out.mkdir(parents=True, exist_ok=True)
for key in ("karabas", "srambo", "Control"):
    d = next(p for p in (ROOT / "runs/builder/e270").iterdir() if key in p.name)
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.ribbon_lay", str(d / "s0/alone_in.kicad_pcb"),
                        str(out / f"ribbon_{key}.kicad_pcb")], capture_output=True, text=True, cwd=ROOT)
    try:
        s = json.loads(r.stdout.strip().splitlines()[-1]); s.pop("nets", None)
    except Exception:
        s = r.stderr[-300:]
    print(key, json.dumps(s)[:300])
