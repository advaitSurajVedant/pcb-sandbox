"""E538 audit: copper the finisher added per board/seed. usage: e538_audit.py <dir name under runs/builder/e538>"""
import sys, re, math
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from router.finish import own_finisher as of  # noqa: E402

W = R / "runs/builder/e538" / sys.argv[1]


def items(p):
    t = open(p).read()
    segs = set(re.findall(r'\(segment \(start ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\) \(width ([-\d.]+)\) \(layer "([^"]+)"\)[^\n]*?\(net (\d+)\)', t))
    vias = set(re.findall(r'\(via \(at ([-\d.]+) ([-\d.]+)\) \(size ([-\d.]+)\)[^\n]*?\(net (\d+)\)', t))
    return segs, vias


sb, vb = items(W / "routed.kicad_pcb")
sa, va = items(W / "final.kicad_pcb")
add_s, add_v = sa - sb, va - vb
L = sum(math.hypot(float(s[0]) - float(s[2]), float(s[1]) - float(s[3])) for s in add_s)
ob = of._opens(W / "routed.kicad_pcb", W / "input.kicad_pcb")
oa = of._opens(W / "final.kicad_pcb", W / "input.kicad_pcb")
print(W.name, "added segs", len(add_s), "vias", len(add_v), "len_mm", round(L, 2), "removed segs", len(sb - sa), "vias", len(vb - va))
for s in sorted(add_s):
    print("  seg", s)
for v in sorted(add_v):
    print("  via", v)
print("before", [{k: o[k] for k in o if k in ("net", "class", "a", "b", "pa", "pb")} for o in ob])
print("after ", [{k: o[k] for k in o if k in ("net", "class", "a", "b", "pa", "pb")} for o in oa])
print("keys", list(ob[0].keys()) if ob else None)
