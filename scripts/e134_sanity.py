"""E134 s1 sanity: lift each wire-blocked open's window (without the open), re-lay in v40's order with the finisher.
usage: e134_sanity.py <short> <budget_s> <cell_scale> <cell_min> <wmode: worst|default> [max_opens]
Each window is tried alone on the original routed board (nothing accumulates). Output runs/builder/e134/sanity_<short>_<tag>.json"""
import glob, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e134_relay as R
from router.bundle_finish import blocked as B

short, budget = sys.argv[1], float(sys.argv[2])
scale, cmin, wmode = float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
maxo = int(sys.argv[6]) if len(sys.argv) > 6 else 99
R.SCALE, R.CMIN = scale, cmin
if wmode.startswith("c"):   # c<mm>: default width, this clearance
    cc = float(wmode[1:])

    def _p(b):
        ds = b.GetDesignSettings()
        nc = ds.m_NetSettings.GetDefaultNetclass()
        return max(nc.GetTrackWidth() or 0, ds.m_TrackMinWidth) / R.MM, cc
    B._pitch = _p
elif wmode == "default":
    orig = B._pitch

    def _p(b):
        ds = b.GetDesignSettings()
        nc = ds.m_NetSettings.GetDefaultNetclass()
        w = max(nc.GetTrackWidth() or 0, ds.m_TrackMinWidth)
        c = orig(b)[1] * R.MM
        return w / R.MM, c / R.MM
    B._pitch = _p
a = json.load(open([x for x in glob.glob(R.AUT + "pcbench__*.json") if R.NAMES[short] in x][0]))
src = R.ROOT + "/" + a["routed"]
base = R.pcbnew.LoadBoard(src)
zn = R.zone_nets(base)
R.STUBS.update(R.stubs(base))
npads = {}
for fp in base.GetFootprints():
    for pd in fp.Pads():
        npads[pd.GetNetname()] = npads.get(pd.GetNetname(), 0) + 1
O = R.ROOT + "/runs/builder/e134/"
T = R.Path(O + "%s.san.kicad_pcb" % short)
todo = [it for it in a["list"] if it["class"] == "wires"][:maxo]
per = budget / max(1, len(todo))
t0 = time.monotonic()
rows, whole = [], 0
for it in todo:
    if time.monotonic() - t0 > budget:
        rows.append(dict(net=it["net"], skipped="budget"))
        continue
    win, v40, bund, fixed = R.window_of(src, it["net"], it["blockers"], zn, npads)
    pc = {n: R.net_pads(base, n) for n in win}
    if not win:
        rows.append(dict(net=it["net"], win=0))
        continue
    t1 = time.monotonic()
    R.LAST = None
    laid, tot = R.trial(src, T, it["net"], win, v40, pc, (None, None)) if False else (0, 0)
    # trial() needs openc for its box; use the first window net's pads instead
    openc = (R._end(it["net"], it["a"]), R._end(it["net"], it["b"]))
    laid, tot = R.trial(src, T, it["net"], win, v40, pc, openc)
    ok = laid == tot and tot > 0
    whole += ok
    last = getattr(R, "LAST", None)
    rows.append(dict(net=it["net"], win=len(win), laid=laid, tot=tot, ok=ok, s=round(time.monotonic() - t1),
                     fail=None if ok or not last else dict(net=last[0], a=last[1], b=last[2], r=last[3])))
T.unlink(missing_ok=True)
tag = "%s_%s_%s" % (scale, cmin, wmode)
out = dict(board=short, tag=tag, opens=len(todo), whole=whole, rows=rows, seconds=round(time.monotonic() - t0))
json.dump(out, open(O + "sanity_%s_%s.json" % (short, tag), "w"), indent=1, default=str)
print(json.dumps(dict(board=short, tag=tag, opens=len(todo), whole=whole, s=out["seconds"])))
