"""E413 static DSN check: scoped switch on vs off for ExG, pwm, mppt (path-keyed like the router)."""
import os, sys, json
sys.path.insert(0, ".")
from pathlib import Path
from eval import sexpr
from router.fr_keepout import neck_walled, keepout

R = Path.home() / "pcb-data/pcbench"
os.environ["PCB_NECK_WALLED"] = "scoped"
out = []
for n in ("OpenHardwareExG_Shield_OpenHardwareExG_Shield", "pwm-2420-lus_pwm-2420-lus", "mppt-2420-hc_mppt-2420-hc"):
    d = R / n
    text = (d / "unrouted.dsn").read_text()
    tree = sexpr.parse_file(d / "unrouted.kicad_pcb")
    mt = keepout.board_minima(d / "unrouted.kicad_pro").get("min_track_width", 0.0) if (d / "unrouted.kicad_pro").exists() else 0.0
    new, info = neck_walled.apply(text, tree, mt, neck_walled.scoped_nets(d / "unrouted.kicad_pcb"))
    out.append(dict(board=n[:12], identical=new == text, narrow=info["narrow_mm"], nets=sorted(info["nets"])))
Path("runs/builder/e413").mkdir(parents=True, exist_ok=True)
Path("runs/builder/e413/static.json").write_text(json.dumps(out, indent=1))
for o in out:
    print(json.dumps(o))
