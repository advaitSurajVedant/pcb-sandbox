"""E516 step 2 DSN dry-run (run with /usr/bin/python3, pcbnew): per arm write a board with the copper, export the DSN,
count wires and fixed wires. Arms: own-fixed (lay.json, locked), designer-fixed (e227 copy fix), designer-movable (free).
Writes runs/builder/e516/s2/dsn_dry.json."""
import json, sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "router"))
import e227_handoff as H  # noqa: E402

OUT = ROOT / "runs/builder/e516/s2"
INP = ROOT / "runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/s0/input.kicad_pcb"
DES = ROOT / "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb"
MM = 1e6


def count(board):
    dsn = OUT / "tmp.dsn"
    pcbnew.ExportSpecctraDSN(pcbnew.LoadBoard(str(board)), str(dsn))
    t = dsn.read_text()
    return dict(wires=t.count("(wire"), type_fix=t.count("(type fix)"), type_protect=t.count("(type protect)"), vias_in_wiring=t.count("(via "))


res = {}
# own
lay = json.load(open(OUT / "lay.json"))
b = pcbnew.LoadBoard(str(INP))
nt = nv = 0
for r in lay:
    if not r["ok"]:
        continue
    for t in r["tracks"]:
        c = pcbnew.PCB_TRACK(b)
        c.SetStart(pcbnew.VECTOR2I(int(t["x1"] * MM), int(t["y1"] * MM)))
        c.SetEnd(pcbnew.VECTOR2I(int(t["x2"] * MM), int(t["y2"] * MM)))
        c.SetWidth(int(t["w"] * MM))
        c.SetLayer(pcbnew.F_Cu if t["layer"] == 0 else pcbnew.B_Cu)
        c.SetNet(b.FindNet(t["net"]))
        c.SetLocked(True)
        b.Add(c)
        nt += 1
    for v in r["vias"]:
        c = pcbnew.PCB_VIA(b)
        c.SetPosition(pcbnew.VECTOR2I(int(v["x"] * MM), int(v["y"] * MM)))
        c.SetWidth(int(v["size"] * MM))
        c.SetDrill(int(0.3 * MM))
        c.SetNet(b.FindNet(v["net"]))
        c.SetLocked(True)
        b.Add(c)
        nv += 1
own = OUT / "own_fixed.kicad_pcb"
pcbnew.SaveBoard(str(own), b)
res["own-fixed"] = dict(tracks=nt, vias=nv, bundles=[f'{r["a"]}-{r["b"]}' for r in lay if r["ok"]], **count(own))
for mode, name in (("fix", "designer-fixed"), ("free", "designer-movable")):
    out = OUT / f"{name}.kicad_pcb"
    rr = H.copy(str(INP), str(DES), str(out), mode)
    res[name] = dict(tracks=rr["tracks"], vias=rr["vias"], bundles=rr["bundles"], **count(out))
res["plain"] = count(INP)
(OUT / "dsn_dry.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
