"""E308: offline export check on the e299b karabas run: board lane copper (stage 01) vs the dsn fix wires."""
import json, shutil, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
from router.fr_keepout import lane_ribbon as L
D = R / "runs/builder/e299b/karabas"
w = Path(tempfile.mkdtemp(dir=R / "runs/builder"))
shutil.copy(D / "stages/01-ribbons.kicad_pcb", w / "ribbon.kicad_pcb")
t = json.load(open(R / "runs/builder/e306/table.json"))
nets = set(r["lane"] for r in t["rows"])
L.UNGATED[:] = [dict(net=n, layer="F.Cu", pts=[(0, 0), (1, 1)]) for n in nets]
r = L.export_check(w, (D / "fr-work/board.dsn").read_text())
print(json.dumps(r))
shutil.rmtree(w)
