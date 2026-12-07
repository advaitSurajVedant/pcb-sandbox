import sys, glob, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from router import e589_launch as L
import router.e596_build as B

cs, ch = B.cands()
ids = {i: cs[i]["poses"]["IC1"] for i in range(6, 16)}
files = sorted(glob.glob(str(ROOT / "runs/e596/arms/*/FREE-*/placed.kicad_pcb")))
files += sorted(glob.glob(str(ROOT / "runs/e595/avr/arms/*/*/placed.kicad_pcb")))
files += [str(L.V10 / B.NAME / "place/placed.kicad_pcb")]
out = ["| layout | IC1 x,y,turn | " + " | ".join("C%03d" % i for i in ids) + " |", "|---|---|" + "---|" * len(ids)]
out.append("| spots | | " + " | ".join("%.1f,%.1f,%d" % tuple(v[:3]) for v in ids.values()) + " |")
for f in files:
    p = L.poses(Path(f).read_text()).get("IC1")
    if not p:
        continue
    k = f.replace(str(ROOT) + "/", "").replace("runs/", "").replace("/placed.kicad_pcb", "")
    out.append("| %s | %.1f,%.1f,%d | " % (k[-60:], p[0], p[1], p[2]) + " | ".join(
        "%.1f%s" % (math.hypot(p[0] - v[0], p[1] - v[1]), "=" if abs((p[2] - v[2] + 180) % 360 - 180) < 1 else "")
        for v in ids.values()) + " |")
Path(ROOT / "runs/e597/tableA.md").write_text("\n".join(out))
print("\n".join(out))
