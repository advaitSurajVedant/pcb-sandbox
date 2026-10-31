"""E273 d2: split class a (copper between) by kind, on E271 A0 same-side FANOUT pairs. Informational."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as S, e268_parts as P
ap, ROOT = S.ap, S.ROOT
import e256_lib
E = ROOT / "runs/builder/e270"
V = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
NM = {}
KEYS = ("a1", "a2", "a3", "a4", "b", "c", "d")


def same_side(n):
    S.RUN = P.RUN = E
    r = P.run(n)
    b = ap.parse_board(E / n / "s0/routed.kicad_pcb")
    ob = ap._segs_by_net(b)
    keep = set()
    mm = 0
    for pr in r["pairs"]:
        if pr["cls"] != "FANOUT":
            continue
        px, py = pr["part_xy"]
        dirs = []
        via = False
        for net in pr["pair"]:
            pads = [q for q in b["pads"] if b["nets"][q[7]] == net]
            if not pads:
                continue
            q = min(pads, key=lambda q: math.hypot(q[0] - px, q[1] - py))
            if any(b["nets"][v[4]] == net and math.hypot(v[0] - q[0], v[1] - q[1]) < 3 for v in b["vias"]):
                via = True
            best = None
            for s in ob.get(net, []):
                for a, c in ((0, 2), (2, 0)):
                    d = math.hypot(s[a] - q[0], s[a + 1] - q[1])
                    if d < 0.8 and (best is None or d < best[0]):
                        best = (d, s[c] - s[a], s[c + 1] - s[a + 1])
            if best:
                dirs.append(best[1:])
        if not via and len(dirs) == 2:
            l0, l1 = math.hypot(*dirs[0]), math.hypot(*dirs[1])
            if (dirs[0][0] * dirs[1][0] + dirs[0][1] * dirs[1][1]) / max(l0 * l1, 1e-9) >= 0:
                keep.add(frozenset(pr["pair"]))
                mm += pr["mm"]
    return keep, mm


def blocker(g, x, y, layer, ok):
    for it in g.get((int(x // S.CELL), int(y // S.CELL), layer), ()):
        if it[2] in ok:
            continue
        d = ap._pt_seg(x, y, it[1]) if it[0] == "s" else math.hypot(x - it[1][0], y - it[1][1])
        if d < 0.05 + it[3]:
            return it
    return None


def samples(bundles, g, ob, open_nets, nid, only, nl):
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    out = []
    for i, bd in enumerate(bundles):
        pp = min(bd["pitch_a"], bd["pitch_b"])
        ratio = max(bd["pitch_a"], bd["pitch_b"]) / max(pp, 1e-6)
        for n1, n2 in zip(bd["nets"], bd["nets"][1:]):
            if frozenset((n1, n2)) not in only or owner[n1] != i or owner[n2] != i or n1 in open_nets or n2 in open_nets:
                continue
            s2 = ob.get(n2) or []
            ok = {nid.get(n1, -9), nid.get(n2, -9), 0}
            for s in ob.get(n1) or []:
                L = math.hypot(s[2] - s[0], s[3] - s[1])
                if L < 1e-6:
                    continue
                ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
                lim = max(0.6, 2.5 * (s[4] + 0.15), 1.2 * pp)
                n = max(1, int(L / 0.25))
                w = L / n
                for k in range(n):
                    px, py = s[0] + ux * (k + .5) * w, s[1] + uy * (k + .5) * w
                    best = None
                    for o in s2:
                        if o[5] != s[5]:
                            continue
                        Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                        if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                            continue
                        dx, dy = o[2] - o[0], o[3] - o[1]
                        t = max(0, min(1, ((px - o[0]) * dx + (py - o[1]) * dy) / (dx * dx + dy * dy)))
                        q = (o[0] + t * dx, o[1] + t * dy)
                        d = math.hypot(px - q[0], py - q[1])
                        if best is None or d < best[0]:
                            best = (d, q)
                    if best is None:
                        continue
                    d, q = best
                    if d <= lim:
                        continue
                    m = max(2, int(d / 0.2))
                    cls = None
                    other = False
                    for j in range(1, m):
                        x = q[0] + (px - q[0]) * j / m
                        y = q[1] + (py - q[1]) * j / m
                        it = blocker(g, x, y, s[5], ok)
                        if it is not None:
                            if it[0] == "p":
                                cls = "a1"
                            else:
                                nn = NM.get(it[2])
                                cls = ("a2" if owner[nn] == i else "a3") if nn in owner else "a1"
                            break
                        if not other:
                            for l in range(nl):
                                if l != s[5] and blocker(g, x, y, l, ok):
                                    other = True
                    if cls is None:
                        cls = "a4" if other else "b" if ratio >= 1.5 else "c" if d < 2 * lim else "d"
                    out.append((cls, w))
    return out


def tab(sm):
    c = defaultdict(float)
    for k, w in sm:
        c[k] += w
    t = {k: round(c[k]) for k in KEYS}
    t["total"] = round(sum(c.values()))
    return t


res = {}
tot = defaultdict(lambda: defaultdict(float))
L = ["# E273 d2 (informational): spread mm on E271 A0 same-side pairs by what lies between the wires on their layer. a1 pad/via/non-bundle wire; a2 same-bundle wire; a3 other-bundle wire; a4 copper only on other layer; b/c/d as d1"]
for n in sorted(p.name for p in E.iterdir() if (p / "s0/routed.kicad_pcb").exists()):
    only, a0mm = same_side(n)
    inp = E / n / "s0/input.kicad_pcb"
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    row = {"A0_same_side_mm": round(a0mm), "pairs": len(only)}
    boards = [("alone", E / n / "s0/routed.kicad_pcb"), ("v40", V / n / "s0/routed.kicad_pcb")]
    try:
        boards.append(("designer", e256_lib.norm_path(ap._designer(ROOT, n))))
    except Exception as e:
        row["designer_err"] = repr(e)[:80]
    for tag, f in boards:
        if not Path(f).exists():
            continue
        b = ap.parse_board(f)
        NM.clear()
        NM.update(dict(enumerate(b["nets"])))
        on = set() if tag == "designer" else {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
        nid = {x: i for i, x in enumerate(b["nets"])}
        sm = samples(bundles, S.build_grid(b), ap._segs_by_net(b), on, nid, only, len(b["layers"]))
        row[tag] = tab(sm)
    if "alone" in row and "designer" in row:
        row["alone_minus_designer"] = row["alone"]["total"] - row["designer"]["total"]
    res[n] = row
    L.append(f"- {n.split('__')[-1]}: {json.dumps(row)}")
    for tag in ("alone", "v40"):
        for k, v in row.get(tag, {}).items():
            tot[tag][k] += v
L.append("TOTAL " + json.dumps({t: dict(c) for t, c in tot.items()}))
(ROOT / "runs/builder/e273/d2.md").write_text("\n".join(L) + "\n")
print("\n".join(L)[:3800])
