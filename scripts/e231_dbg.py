import sys
sys.path.insert(0, ".")
from pathlib import Path
from eval import sexpr, geom
from router.fr_keepout import neck_walled as nw
d = Path.home() / "pcb-data/pcbench" / sys.argv[1]
text = (d / "unrouted.dsn").read_text()
cls = nw._classes(text)
print([(c[0], len(c[1]), c[2], c[3]) for c in cls])
tree = sexpr.parse_file(d / "unrouted.kicad_pcb")
pads = geom.pads(tree)
tree = [tree[0]] + [(["footprint"] + n[1:]) if isinstance(n, list) and sexpr.head(n) == "module" else n for n in tree[1:]]
pads = geom.pads(tree)
print(len(pads), [(p.ref, p.number, p.net, p.layers, round(p.w, 2), round(p.h, 2), p.angle) for p in pads if p.ref == sys.argv[2] and p.number == sys.argv[3]])
cw = {t.strip('"'): c[2] for c in cls if c[2] > 0.25 for t in c[1]}
print(list(cw.items())[:5])
print(nw.walled_nets(tree, cw, {k: 0.2032 for k in cw}))
