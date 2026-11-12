import json
from pathlib import Path
E = Path("runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2")
for key in ("74Logic", "mppt", "OpenHardwareExG", "AmpOne", "ThinkerShield", "P8000"):
    d = [p for p in E.glob("*") if key in p.name][0]
    for ln in (d / "s0" / "candidate.log").read_text(errors="replace").splitlines():
        if ln.startswith('{"router"'):
            j = json.loads(ln)
            dl = {k: v.get("deleted") for k, v in j.items() if isinstance(v, dict) and v.get("deleted") is not None}
            print(key, dl, str(j.get("board_rules"))[:200])
