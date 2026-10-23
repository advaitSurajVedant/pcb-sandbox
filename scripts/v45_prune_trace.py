"""pcb-fvf0 part 1 (informational): contacts along the flagged segment; opens when it is deleted / trimmed."""
import copy, math, sys
from pathlib import Path
sys.path.insert(0, ".")
from eval import drc, geom, metrics, sexpr  # noqa: E402

H = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"
UU = "4f314d88-d0c2-4d3e-bafd-dd147a56527b"
d = Path(f"runs/eval/fr-keepout@v44-e11-r1/dev-v2-rs2/{H}/s0")
tree = sexpr.parse_file(d / "routed.kicad_pcb")
nm = geom.netmap(tree)
seg = next(c for c in geom.copper(tree) if geom.uuid_of(c) == UU)
a, b = geom.xy(seg, "start"), geom.xy(seg, "end")
net = geom.net_of(seg, nm)
L = math.dist(a, b)
print("seg", a, b, "len", round(L, 3), "net", net, "layer", geom.layers_of(seg))

def along(p):
    t = ((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/L**2
    t = max(0, min(1, t))
    q = (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]))
    return t*L, math.dist(p, q)

for p in geom.pads(tree, nm):
    if p.net == net:
        s, dist = along((p.x, p.y))
        if dist < max(p.w, p.h)/2+0.1:
            print("pad", p.ref, p.number, p.layers[:2], "s=%.2f off=%.2f" % (s, dist))
for c in geom.copper(tree):
    if c is seg or geom.net_of(c, nm) != net:
        continue
    for q in geom.end_points(c):
        s, dist = along(q)
        if dist < 0.15:
            print(sexpr.head(c), geom.layers_of(c), "end s=%.2f off=%.3f" % (s, dist), geom.uuid_of(c)[:8])

def opens(t, tag):
    p = d.parent / f"_{tag}.kicad_pcb"
    p.write_text(sexpr.dump(t))
    r = drc.run(p, rules_from=d / "routed.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
    p.unlink()
    return r["unconnected"]

print("opens as routed", opens(tree, "x0"))
t2 = copy.deepcopy(tree)
t2[:] = [c for c in t2 if geom.uuid_of(c) != UU]
print("opens segment deleted", opens(t2, "x1"))

# trim: free end (a) pulled back to the nearest interior contact (the other track's end at s=11.89 from a)
other = next(c for c in geom.copper(tree) if (geom.uuid_of(c) or "").startswith("7420a5e9"))
cand = min(geom.end_points(other), key=lambda q: along(q)[1])
print("contact end", cand, "s", along(cand))
t3 = copy.deepcopy(tree)
s3 = next(c for c in geom.copper(t3) if geom.uuid_of(c) == UU)
st = sexpr.find(s3, "start")
st[1], st[2] = repr(cand[0]), repr(cand[1])
print("opens trimmed", opens(t3, "x2"))
p = d.parent / "_x3.kicad_pcb"; p.write_text(sexpr.dump(t3))
rep = drc.run(p, rules_from=d / "routed.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
p.unlink()
print("dangling after trim", [(v["type"], [i.get("description") for i in v["items"]]) for v in rep["report"].get("violations") or [] if "dangling" in v.get("type", "")])
