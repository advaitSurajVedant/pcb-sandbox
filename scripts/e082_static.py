"""E082 static check: old vs new DSN per board (kicad export-dsn, no Freerouting)."""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

from eval import kicad_py, sexpr
from router.fr_keepout import keepout, rules

ROOT = Path("/home/advait/pcb-data/pcbench")
rules.ENABLED = True
out = {}
KEYS = ("min_via_diameter", "min_through_hole_diameter", "min_via_annular_width", "min_copper_edge_clearance")


def bnd(t):
    m = re.search(r"\(boundary\s*\(path\s+\S+\s+0\s+([^)]*)\)", t)
    return m.group(1).split()[:8] if m else []


for b in sys.argv[1:]:
    d = Path("runs/builder/e077/run") / b / "arm1"
    pcb = d / "input.kicad_pcb"
    work = Path(tempfile.mkdtemp())
    shutil.copy(pcb, work / "board.kicad_pcb")
    pro = next(iter(d.glob("*.kicad_pro")), None)
    if pro:
        shutil.copy(pro, work / "board.kicad_pro")
    try:
        kicad_py.run("export-dsn", work / "board.kicad_pcb", work / "board.dsn")
    except Exception as e:  # noqa: BLE001
        out[b] = {"error": str(e)[:100]}
        continue
    tree = sexpr.parse_file(pcb)
    minima = keepout.board_minima(work / "board.kicad_pro")
    t0 = keepout.clamp_dsn(keepout.patch_dsn((work / "board.dsn").read_text(), keepout.netless_items(tree)), minima)
    t0, _ = keepout.inflate_edge_keepouts(t0, minima.get("min_copper_edge_clearance", 0))
    t1, info = rules.apply_board_rules(t0, tree, minima)
    out[b] = {"minima": {k: minima[k] for k in KEYS}, "dsn_clr_um": rules.default_clearance_um(t0),
              "pads": {k: v for k, v in info.items() if k not in ("via_padstacks", "boundary_inset_um")},
              "vias": [(c["old"], c["new"], c["annular"]) for c in info["via_padstacks"]],
              "boundary_inset_um": info["boundary_inset_um"], "bnd_old": bnd(t0), "bnd_new": bnd(t1)}
Path("runs/builder/e082").mkdir(parents=True, exist_ok=True)
json.dump(out, open("runs/builder/e082/static.json", "w"), indent=1)
print(json.dumps({k: (v.get("pads"), v.get("boundary_inset_um"), v.get("error")) for k, v in out.items()})[:600])
