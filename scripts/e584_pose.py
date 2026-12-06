"""E584: per-part pose ours v designer, bobc: pin-1 offset from pad centroid. Prints <=20 lines."""
import importlib.util, statistics, sys
sp = importlib.util.spec_from_file_location("p", "scripts/e583_paired.py")
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
board = sys.argv[1] if len(sys.argv) > 1 else "bobc_matrix_clock"
refs = sys.argv[2].split(",") if len(sys.argv) > 2 else ["U2", "U3", "U4", "DS3", "DS4"]
o = m.footprints(sys.argv[3] if len(sys.argv) > 3 else f"runs/e581/out/r1/{board}/placed.kicad_pcb")
d = m.footprints(f"runs/e580/out/r1/{board}/placed.kicad_pcb")
def cen(fp):
    xs = [p[1] for p in fp["pads"]]; ys = [p[2] for p in fp["pads"]]
    return sum(xs)/len(xs), sum(ys)/len(ys)
def p1(fp):
    c = cen(fp)
    for n, x, y in fp["pads"]:
        if n == "1":
            return round(x-c[0], 2), round(y-c[1], 2)
for r in refs:
    if r in o and r in d:
        print(r, "ours", o[r]["rot"], o[r]["side"], p1(o[r]), "des", d[r]["rot"], d[r]["side"], p1(d[r]), "npads", len(o[r]["pads"]))
