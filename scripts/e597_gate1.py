import sys, time, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from router import e589_launch as L
from router.place import bigfirst_any as G, pcb_ops
L.OUT = ROOT / "runs/e597"
b = sys.argv[1]
S = L.V10 / b / "place"
d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
ch = G.chain(d)
pl = L.poses((S / "placed.kicad_pcb").read_text())
cs = G.candidates_any(d, {r: pl[r][:3] for r in ch["big"] if r in pl})
t = time.time()
x = L.build_layout(b, "C000", "state0", {r: tuple(v) for r, v in cs[0]["poses"].items()})
print(json.dumps({k: x.get(k) for k in ("p0", "placer_rc", "pin_exact")}), "%.0fs" % (time.time() - t))
