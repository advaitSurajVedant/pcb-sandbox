"""E475 s1: karabas bus wires pin to pin, no fans fixed. usage: e475_s1.py H|C.
H = hug bonus 0.5; C = E213 cost 1+5*min(dist,1) to previous wire. No router change, no job."""
import os, sys
ROW = sys.argv[1]; os.environ["E474_ROW3"] = "2"
os.environ["E472_PADM"] = "box"; os.environ.setdefault("E472_ROW", "b"); os.environ["E472_DIAG"] = "1"
OUTD = "runs/builder/e475/s1/row" + ROW + (sys.argv[2][:1] if len(sys.argv) > 2 else "") + "/"
src = open("scripts/e472_s2.py").read()
a_ = src.index("pieces, vias, report = [], [], []\nt_all")
b_ = src.index("# ------- joint fans")
INJ = open("scripts/e473_inject.py").read()
CUT = open("scripts/e474_cut.py").read()
INJ = INJ.replace("FANINFO = []", CUT + "\nFANINFO = []", 1)
old = '_SRCFILE = DES if SRC_ == "designer" else "runs/builder/e472/s2_b/lay.kicad_pcb"'
assert old in INJ
INJ = INJ.replace(old, '_SRCFILE = DES')
DRV = 'K_ = "designer"\nexec(INJ_, globals())\n'
L = open("scripts/e474_s3_lanes.py").read()


def rep(o, n):
    global L
    assert o in L, o
    L = L.replace(o, n, 1)


rep('_fan_p = [q for q in pieces if q["pin"] is not None]', '_fan_p = []')
rep('_fan_v = [v for v in vias if v.get("pin") is not None and not v.get("lane")]', '_fan_v = []')
rep("ng = g + wt * (0.5 if (H_ is not None and H_[nr, nc]) else 1.0)", "ng = g + wt * (H_[nr, nc] if H_ is not None else 1.0)")
rep("hs = 0.5 if hug else 1.0", "hs = HS_")
rep("pops > 1500000", "pops > POPCAP")
rep("hug[l] = (dist_mm(raster_pts([(s[0], s[1]) for s in sg])) < pe + 0.12) if sg else np.zeros((mH, mW), bool)",
    "hug[l] = (np.where(dist_mm(raster_pts([(s[0], s[1]) for s in sg])) < pe + 0.12, 0.5, 1.0) if ROWX == 'H' else 1.0 + 5.0 * np.minimum(dist_mm(raster_pts([(s[0], s[1]) for s in sg])), 1.0)) if sg else np.ones((mH, mW))")
POP = int(sys.argv[2]) if len(sys.argv) > 2 else 1500000
L = "ROWX = %r\nHS_ = %r\nPOPCAP = %d\n" % (ROW, 0.5 if ROW == "H" else 1.0, POP) + L
rep('runs/builder/e474/s3/row%d_laid.json" % ROW3', OUTD[:-1] + '_laid.json"')
src = src[:a_] + "INJ_ = %r\n" % INJ + DRV + "\n" + L + "\n" + src[b_:]
src = src.replace('"runs/builder/e472/s2_%s/" % ROW', repr(OUTD))
src = src.replace('exec(open("scripts/_e472_diag.py").read(), globals())', 'pass')
src = src.replace("exec(TAIL, globals())", open("scripts/e474_padtrue.py").read() + "\nexec(TAIL, globals())", 1)
os.makedirs(OUTD, exist_ok=True)
exec(compile(src, "e475s1_patched", "exec"), {"__name__": "__main__"})
