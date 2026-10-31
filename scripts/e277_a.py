"""E277 part A: a3 mm (other bundle's wire between a bundle's wires) by bundle pair, chords crossing or not. Informational."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
src = (HERE / "e273_d2.py").read_text()
head = src.split("res = {}")[0]
head = head.replace('cls = ("a2" if owner[nn] == i else "a3") if nn in owner else "a1"',
                    'cls = ("a2" if owner[nn] == i else "a3") if nn in owner else "a1"; blk = owner.get(nn)')
head = head.replace("cls = None\n                    other", "cls = None; blk = None\n                    other")
head = head.replace("out.append((cls, w))", "out.append((cls, w, i, blk))")
head = head.replace("Path(__file__)", "Path(HERE_FILE)")
g = {"__name__": "e277", "HERE_FILE": str(HERE / "e273_d2.py")}
exec(compile(head, "e273_head", "exec"), g)
S, ap, E, NM = g["S"], g["ap"], g["E"], g["NM"]


def chord(bd):
    n = len(bd["ends_a"])
    a = [sum(p[k] for p in bd["ends_a"]) / n for k in (0, 1)]
    b = [sum(p[k] for p in bd["ends_b"]) / n for k in (0, 1)]
    return a, b


def cross(c1, c2):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    (a, b), (c, d) = c1, c2
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


L = ["# E277 part A (informational): a3 mm on the bundle-only (E270 alone) boards, by bundle pair; chord = mean pin end A to mean pin end B"]
for n in ("pcbench__karabas-nano_karabas-nano-revB", "pcbench__srambo_1_srambo_1", "pcbench__kitspace_Control_20Board"):
    only, _ = g["same_side"](n)
    inp = E / n / "s0/input.kicad_pcb"
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    b = ap.parse_board(E / n / "s0/routed.kicad_pcb")
    NM.clear()
    NM.update(dict(enumerate(b["nets"])))
    on = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    nid = {x: i for i, x in enumerate(b["nets"])}
    sm = g["samples"](bundles, S.build_grid(b), ap._segs_by_net(b), on, nid, only, len(b["layers"]))
    ch = [chord(bd) for bd in bundles]
    pair = {}
    tot = {"cross": 0.0, "nocross": 0.0}
    for cls, w, i, j in sm:
        if cls != "a3" or j is None:
            continue
        pair[(i, j)] = pair.get((i, j), 0) + w
        tot["cross" if cross(ch[i], ch[j]) else "nocross"] += w
    a3 = sum(tot.values())
    L.append("- %s: a3 %.0f mm; at crossing pairs %.0f (%d%%), not crossing %.0f; bundles %d" % (
        n.split("__")[-1], a3, tot["cross"], 100 * tot["cross"] / max(a3, 1), tot["nocross"], len(bundles)))
    for (i, j), mm in sorted(pair.items(), key=lambda x: -x[1])[:6]:
        L.append("    %s-%s(%dw) by %s-%s(%dw): %.0f mm, chords %s" % (
            bundles[i]["a"], bundles[i]["b"], bundles[i]["wires"], bundles[j]["a"], bundles[j]["b"],
            bundles[j]["wires"], mm, "cross" if cross(ch[i], ch[j]) else "no"))
Path("runs/builder/e277").mkdir(parents=True, exist_ok=True)
Path("runs/builder/e277/a.md").write_text("\n".join(L) + "\n")
print("\n".join(L)[:3000])
