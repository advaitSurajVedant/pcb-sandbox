"""E422: does the pour (a whole-layer zone of another net painted as a hard wall) wall these opens? Lay each stuck net on a copy of the v63 run-3
board WITHOUT its zones (finisher, strict search at class width), write the laid copper onto the real board (zone kept), refill, KiCad DRC vs v63.
usage: /usr/bin/python3 scripts/e422_nz.py <nunchuk|poncho|pslab> -> runs/builder/e422/nz_<short>.json (+ board nz_<short>_out.kicad_pcb)"""
import json, sys, re, shutil, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
import section_route3 as R3  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.learn.viaspot import maze_finisher as MF  # noqa: E402
import pcbnew  # noqa: E402

SHORT = sys.argv[1]
BOARDS = {"nunchuk": "nunchuk_rf_hw_NunchukRF_V3", "poncho": "ponchoeduciaaiot_ponchoeduciaaiot", "pslab": "kitspace_PSLab"}
NETS = {"nunchuk": ["NRF_MOSI"], "poncho": ["GND"], "pslab": ["MICout", "AN4", "SDA", "SCL"]}
AUT = json.load(open(ROOT / ("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json" % BOARDS[SHORT])))
BASE = ROOT / AUT["routed"]
inp = ROOT / AUT["input"]
D = ROOT / "runs/builder/e422"
NZ = D / ("nz_%s.kicad_pcb" % SHORT)
OUT = D / ("nz_%s_out.kicad_pcb" % SHORT)
b = pcbnew.LoadBoard(str(BASE))
nz = 0
for z in list(b.Zones()):
    b.Remove(z); nz += 1
b.Save(str(NZ))
for ext in (".kicad_pro", ".kicad_dru"):
    if BASE.with_suffix(ext).exists():
        shutil.copyfile(BASE.with_suffix(ext), NZ.with_suffix(ext))
ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', BASE.read_text(), re.M)}
dd0 = F.drc(BASE)
bk = F.vkeys(dd0)
KM0 = sum(R3.open_by_net(dd0).values())
Fn = MF.Finisher(str(NZ), str(inp))
t0 = time.time()
res_all, laid = {}, []
for o in AUT["list"]:
    if o["net"] not in NETS[SHORT]:
        continue
    r = Fn.lay(o)
    res_all[o["net"]] = None if not r else {"vias": len(r["vias"]), "segs": len(r["segs"]), "w": r["w"]}
    if r:
        ls, _ = MF.lines_for(Fn, ids, o["net"], r)
        laid.append(ls)
        Fn.paint(Fn.idx[o["net"]], r["w"], r["segs"], r["vias"])
    print(o["net"], res_all[o["net"]], round(time.time() - t0), flush=True)
info = {"zones_removed": nz, "laid": res_all, "route_s_baseline": AUT.get("runtime_s")}
if laid:
    MF.write(BASE, OUT, laid)
    F._sidecars(BASE, OUT)
    F.refill(OUT)
    dd = F.drc(OUT)
    nd = F.vdelta(F.vkeys(dd), bk)
    nd.pop("track_dangling|Track", 0)
    info.update(new_drc=nd, kicad_missing_before=KM0, kicad_missing_after=sum(R3.open_by_net(dd).values()))
json.dump(info, open(D / ("nz_%s.json" % SHORT), "w"), indent=1)
print("RESULT", json.dumps(info)[:600])
