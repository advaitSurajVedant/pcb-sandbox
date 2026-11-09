"""E481 s1: did Freerouting see the planned bus where it is merged? Writes runs/builder/e481/s1.json"""
import json, re, sys, math, importlib.util
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location("autopsy", R/"tools/autopsy.py"); ap = importlib.util.module_from_spec(sp); sys.modules["autopsy"] = ap; sp.loader.exec_module(ap)
plan = json.load(open(R/"data/trunks-e478/1efb10c525127ea8.json"))
PS = [s for s in plan["segments"] if s.get("type") == "fix"]; PV = plan["vias"]
W = R/"runs/builder/e478/s3/work/B-aleste"
BUS = ("KK0", "KK1", "KK2")
dsn = open(W/"fr-work/board.dsn").read()
dw = [(m.group(1), [float(x)/1000 for x in m.group(2).split()], m.group(3)) for m in re.finditer(r'\(wire \(path (\S+) \d+\s+([-\d.\s]+)\)\(net "([^"]+)"\)\(type fix\)\)', dsn)]
dwires = []
for l, c, n in dw:
    for k in range(0, len(c)-3, 2): dwires.append(((c[k], -c[k+1]), (c[k+2], -c[k+3]), l, n))
dvias = [(int(m.group(1))/1000, -int(m.group(2))/1000, m.group(3)) for m in re.finditer(r'\(via "[^"]+" (-?\d+) (-?\d+) \(net "([^"]+)"\)\(type fix\)\)', dsn)]
out = {"dsn_fix_wires": len(dwires), "dsn_fix_vias": len(dvias), "plan_segments": len(PS), "plan_vias": len(PV)}
def keyw(a, b, l, n): return (tuple(sorted([(round(a[0], 3), round(a[1], 3)), (round(b[0], 3), round(b[1], 3))])), l, n.split("/")[-1])
pk = {keyw(tuple(s["a"]), tuple(s["b"]), s["layer"], s["net"]) for s in PS}; dk = {keyw(*w) for w in dwires}
out["dsn_vs_plan_wires_same"] = len(pk & dk); out["dsn_only"] = len(dk-pk); out["plan_only"] = len(pk-dk)
pv = {(round(v["x"], 3), round(v["y"], 3)) for v in PV}; dv = {(round(x, 3), round(y, 3)) for x, y, n in dvias}
out["vias_same_pos"] = len(pv & dv); out["vias_dsn_only"] = len(dv-pv); out["vias_plan_only"] = len(pv-dv)
out["plan_layers"] = sorted({s["layer"] for s in PS}); out["dsn_layers"] = sorted({w[2] for w in dwires})
b = ap.parse_board(W/"stages/01-import.kicad_pcb"); nm = b["nets"]; cu = b.get("copper") or ["F.Cu", "B.Cu"]
tr = [((t[0], t[1]), (t[2], t[3]), cu[t[5]] if t[5] < len(cu) else "?", nm[t[6]]) for t in b["tracks"]]
bus = [t for t in tr if t[3].endswith(BUS)]
kb = {keyw(*t) for t in bus}
out["import_bus_tracks"] = len(bus); out["dsn_wires_found_in_import"] = len(dk & kb); out["import_bus_not_in_dsn"] = len(kb-dk)
iv = {(round(v[0], 3), round(v[1], 3)) for v in b["vias"] if nm[v[4]].endswith(BUS)}
out["dsn_vias_in_import"] = len(dv & iv); out["import_bus_vias"] = len(iv)
txt = open(W/"fr-work/board.ses").read()
ses = []
for m in re.finditer(r'^\s{6}\(net "([^"]+)"', txt, re.M):
    st = m.end(); nx = re.search(r'^\s{6}\(net "', txt[st:], re.M); blk = txt[st: st+(nx.start() if nx else len(txt)-st)]
    for w in re.finditer(r'\(path (\S+) \d+\s+([-\d\s]+)\)', blk):
        n = [int(x)/10000 for x in w.group(2).split()]; pts = [(n[k], -n[k+1]) for k in range(0, len(n), 2)]
        for k in range(len(pts)-1): ses.append((pts[k], pts[k+1], w.group(1), m.group(1)))
def inter(a, b_, c, d):
    def o(p, q, r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    return o(a, b_, c)*o(a, b_, d) < 0 and o(c, d, a)*o(c, d, b_) < 0
def onseg(t, S):
    for s in S:
        if s[2] == t[2] and ((math.dist(s[0], t[0]) < .01 and math.dist(s[1], t[1]) < .01) or (math.dist(s[0], t[1]) < .01 and math.dist(s[1], t[0]) < .01)): return True
    return False
nonbus = [t for t in tr if not t[3].endswith(BUS)]
cr = []
for t in nonbus:
    for s in bus:
        if s[2] == t[2] and inter(t[0], t[1], s[0], s[1]): cr.append((t, s)); break
out["geom_crossings_import"] = len(cr)
out["crossing_tracks_in_ses"] = sum(onseg(t, ses) for t, s in cr)
out["crossing_vs_dsn_fix"] = sum(1 for t, s in cr if any(w[2] == t[2] and inter(t[0], t[1], w[0], w[1]) for w in dwires))
out["crossing_bus_seg_in_dsn"] = sum(1 for t, s in cr if keyw(*s) in dk)
out["crossing_nets"] = sorted({t[3] for t, s in cr})[:8]
sc = 0
for t in ses:
    if t[3].endswith(BUS): continue
    if any(w[2] == t[2] and inter(t[0], t[1], w[0], w[1]) for w in dwires): sc += 1
out["ses_tracks_crossing_dsn_fix"] = sc
out["ses_tracks_total"] = len(ses)
json.dump(out, open(R/"runs/builder/e481/s1.json", "w"), indent=1); print(json.dumps(out))
