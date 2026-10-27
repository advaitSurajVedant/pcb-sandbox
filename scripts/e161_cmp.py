import hashlib, re
from pathlib import Path
root = Path(__file__).resolve().parents[1] / "runs/e143"
for b in ("AmpOne_dev-AmpOne", "ThinkerShield_ThinkerShield", "tiny-8088_Computer"):
    h = {}
    for a in ("e161", "off"):
        p = root / a / ("pcbench__" + b) / "routed.kicad_pcb"
        t = re.sub(r'\(uuid "[0-9a-f-]+"\)', "", p.read_text()) if p.exists() else ""
        h[a] = hashlib.md5(t.encode()).hexdigest()[:8]
    e = root / "e161" / ("pcbench__" + b) / "err.log"
    t = e.read_text() if e.exists() else "NOFILE"
    lines = [l for l in t.splitlines() if "e161" in l]
    print(b[:12], h, lines[-2:], len(t), t[-150:].replace("\n", "|") if not lines else "")
