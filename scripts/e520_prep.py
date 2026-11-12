"""E520 prep (run with /usr/bin/python3, pcbnew): karabas input + designer copper of bundles #17 #0 #7 #18 fixed
(E227 copy, subset of nets), DSN export through pcbnew, count fixed wires/vias vs copied. Writes runs/builder/e520/."""
import json, sys, re
from pathlib import Path
import pcbnew
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "router"))
import e227_handoff as H
OUT = ROOT / "runs/builder/e520"
INP = ROOT / "runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/input.kicad_pcb"
DES = ROOT / "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
SEL = (17, 0, 7, 18)
bl = json.load(open(ROOT / "runs/builder/e519/bundles.json"))["list"]
nets = set(n for k in SEL for n in bl[k]["nets"])
print("nets", len(nets), [(k, bl[k]["a"], bl[k]["b"]) for k in SEL])
H.bundle_nets = lambda inp: (nets, len(SEL), sum(bl[k]["wires"] for k in SEL))
out = OUT / "designer-fixed.kicad_pcb"
rep = OUT / "copy_report.json"
r = H.copy(str(INP), str(DES), str(out), "fix", str(rep))
def count(board):
    dsn = OUT / "tmp.dsn"
    pcbnew.ExportSpecctraDSN(pcbnew.LoadBoard(str(board)), str(dsn))
    t = dsn.read_text()
    return dict(wires=t.count("(wire"), type_fix=t.count("(type fix)"), vias_in_wiring=t.count("(via "), dsn_lines=len(t.splitlines()))
res = dict(copied=r, dfr=count(out), plain=count(INP))
b = pcbnew.LoadBoard(str(out))
res["locked_in_board"] = dict(tracks=sum(1 for t in b.GetTracks() if t.Type() != pcbnew.PCB_VIA_T and t.IsLocked()),
                               vias=sum(1 for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.IsLocked()))
(OUT / "dsn_dry.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
