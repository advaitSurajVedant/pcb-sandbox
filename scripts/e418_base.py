"""E418: KiCad missing count of untouched E411 boards (sanity). usage: e418_base.py <wi>"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
wi = int(sys.argv[1])
src = (ROOT / "scripts/e414_pairs.py").read_text().split('out = {"sq"')[0]
g = {"__name__": "x", "__file__": str(ROOT / "scripts/e414_pairs.py")}
sys.argv = ["x", str(wi)]
exec(src, g)
E = g["g"]["g"]
F, R3, bk = E["F"], E["R3"], E["bk"]
import shutil
d = ROOT / "runs/builder/e418" / ("base_w%d.kicad_pcb" % wi)
shutil.copy(g["BASE"], d)
F._sidecars(g["BASE"], d)
F.refill(d)
dd = F.drc(d)
nd = F.vdelta(F.vkeys(dd), bk)
print("BASE", wi, sum(R3.open_by_net(dd).values()), nd.pop("track_dangling|Track", 0), nd)
