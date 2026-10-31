"""E278 step 4: run lane_ribbon_lay on karabas and srambo inputs, print a summary. usage: python3 scripts/e278_lay_test.py"""
import json, subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[1]
out = R / "runs/builder/e278/c"; out.mkdir(parents=True, exist_ok=True)
for b in ("karabas", "srambo"):
    s = next(p for p in (R / "runs/builder/e270").iterdir() if b in p.name) / "s0/alone_in.kicad_pcb"
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", str(s), str(out / (b + ".rib.kicad_pcb"))],
                       capture_output=True, text=True, cwd=R)
    try:
        d = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        print(b, "ERR", (r.stderr or r.stdout)[-400:]); continue
    (out / (b + ".lay.json")).write_text(json.dumps(d))
    print(b, "laid", d["laid"], "/", len(d["groups"]), "wires", d["wires"])
    print([(g["wires"], g.get("length_mm"), g.get("why")) for g in d["groups"]])
