"""E551 s1: split lost bundle mm (v71 t1) into SAME-LAYER-APART / LAYER-SPLIT / OTHER-PATH + unrouted, dry compaction bound. Informational."""
import importlib.util, json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e256_lib  # noqa
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
SRC = ROOT / "runs/autopsy/fr-keepout@v71-e14-t1/dev-v2-rs2"
OUT = ROOT / "runs/builder/e553"
CLR = 0.15


def nearest_par(px, py, ux, uy, layer, segs, same):
    best = None
    for o in segs:
        if (o[5] == layer) != same:
            continue
        Lo = math.hypot(o[2] - o[0], o[3] - o[1])
        if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
            continue
        d = ap._pt_seg(px, py, o)
        if best is None or d < best[0]:
            dx, dy = o[2] - o[0], o[3] - o[1]
            L2 = dx * dx + dy * dy
            t = max(0.0, min(1.0, ((px - o[0]) * dx + (py - o[1]) * dy) / L2))
            best = (d, o[0] + t * dx, o[1] + t * dy, o)
    return best


def clear_strip(p, q, d, tgt, w1, layer, foreign):
    """strip from p toward q, net1's centre moving 0..(d-tgt): foreign copper within w1/2+clr?"""
    L = d - tgt
    if L <= 0:
        return True
    ux, uy = (q[0] - p[0]) / d, (q[1] - p[1]) / d
    steps = max(1, int(L / 0.1))
    for k in range(steps + 1):
        rx, ry = p[0] + ux * L * k / steps, p[1] + uy * L * k / steps
        for kind, o in foreign(rx, ry):
            if kind == "s":
                if o[5] == layer and ap._pt_seg(rx, ry, o) < o[4] / 2 + w1 / 2 + CLR:
                    return False
            elif kind == "v":
                if math.hypot(rx - o[0], ry - o[1]) < o[2] / 2 + w1 / 2 + CLR:
                    return False
            else:
                if o[6] >> layer & 1 and math.hypot(rx - o[0], ry - o[1]) < max(o[2], o[3]) / 2 + w1 / 2 + CLR:
                    return False
    return True


def run(name):
    j = json.load(open(SRC / f"{name}.json"))
    inp, rt = ROOT / j["input"], ROOT / j["routed"]
    des = j["designer"]
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    b, dd = ap.parse_board(rt), ap.parse_board(e256_lib.norm_path(des))
    open_nets = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    ob, db = ap._segs_by_net(b), ap._segs_by_net(dd)
    cell = 1.0
    gs = {}
    for t in b["tracks"]:
        for gx in range(int(min(t[0], t[2]) // cell), int(max(t[0], t[2]) // cell) + 1):
            for gy in range(int(min(t[1], t[3]) // cell), int(max(t[1], t[3]) // cell) + 1):
                gs.setdefault((gx, gy), []).append(("s", t, t[6]))
    for v in b["vias"]:
        gs.setdefault((int(v[0] // cell), int(v[1] // cell)), []).append(("v", v, v[4]))
    for p in b["pads"]:
        gs.setdefault((int(p[0] // cell), int(p[1] // cell)), []).append(("p", p, p[7]))
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    R = dict(w310=0,far=0,olay=0,none=0,board=name, D=0, K=0, lost=0, apart=0, split=0, other=0, unrouted=0, bound=0)
    for i, bd in enumerate(bundles):
        pp = min(bd["pitch_a"], bd["pitch_b"])
        for n1, n2 in zip(bd["nets"], bd["nets"][1:]):
            if owner[n1] != i or owner[n2] != i:
                continue
            dm = ap._side_by_side(db.get(n1), db.get(n2), pitch=pp)
            om = ap._side_by_side(ob.get(n1), ob.get(n2), pitch=pp)
            lost = max(0.0, dm - om)
            R["D"] += dm
            R["K"] += min(om, dm)
            R["lost"] += lost
            if lost <= 0:
                continue
            if n1 in open_nets or n2 in open_nets:
                R["unrouted"] += lost
                continue
            s1, s2 = ob.get(n1) or [], ob.get(n2) or []
            skip = {b["nets"].index(n1), b["nets"].index(n2)}

            def foreign(x, y):
                out = []
                cx, cy = int(x // cell), int(y // cell)
                for gx in (-1, 0, 1):
                    for gy in (-1, 0, 1):
                        for kind, o, nn in gs.get((cx + gx, cy + gy), ()):
                            if nn not in skip:
                                out.append((kind, o))
                return out
            cnt = dict(apart=0.0, split=0.0, other=0.0, w310=0.0, far=0.0, olay=0.0, none=0.0)
            brd = 0.0
            for s in s1:
                L = math.hypot(s[2] - s[0], s[3] - s[1])
                if L < 1e-6:
                    continue
                ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
                dmax = max(0.6, 2.5 * (s[4] + CLR), 1.2 * pp)
                n = max(1, int(L / 0.25))
                w = L / n
                for k in range(n):
                    px, py = s[0] + ux * (k + .5) * w, s[1] + uy * (k + .5) * w
                    sm = nearest_par(px, py, ux, uy, s[5], s2, True)
                    if sm and sm[0] <= dmax:
                        continue
                    if sm and sm[0] <= 3 * pp:
                        cnt["apart"] += w
                        continue
                    o2 = nearest_par(px, py, ux, uy, s[5], s2, False)
                    if o2 and o2[0] <= dmax:
                        cnt["split"] += w
                        continue
                    cnt["other"] += w
                    if sm and sm[0] <= 10 * pp:
                        cnt["w310"] += w
                        tgt = max(pp, s[4] / 2 + sm[3][4] / 2 + CLR)
                        if sm[0] > tgt + 0.05 and clear_strip((px, py), sm[1:3], sm[0], tgt, s[4], s[5], foreign):
                            brd += w
                    elif sm:
                        cnt["far"] += w
                    elif o2:
                        cnt["olay"] += w
                    else:
                        cnt["none"] += w
            tot = cnt["apart"]+cnt["split"]+cnt["other"]
            if tot < 1e-9:
                continue
            f = min(1.0, lost / tot)
            for k in cnt:
                R[k] += cnt[k] * f
            R["bound"] += brd * f
    return R


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [run(n) for n in sorted(p.stem for p in SRC.glob("pcbench__*.json"))]
    ks = ["other", "w310", "bound", "far", "olay", "none"]
    L = ["# E553 other-path split by partner (informational; v71 e14-t1; same sampling as E551)", "",
         "| board | other-path mm | same-layer 3-10x | 3-10x clear strip | same-layer >10x | other layer | none |", "|" + "---|" * 7]
    T = dict.fromkeys(ks, 0.0)
    for r in rows:
        for k in ks:
            T[k] += r[k]
        L.append(f"| {r['board'][:34]} | " + " | ".join(f"{r[k]:.0f}" for k in ks) + " |")
    call = "REOPEN" if T["bound"] >= 1000 else "CLOSED"
    L += ["| TOTAL | " + " | ".join(f"{T[k]:.0f}" for k in ks) + " |", "", f"CALL: {call} (3-10x clear mm {T['bound']:.0f} vs 1000)", "",
          "Method: E551 sampling (0.25 mm, nearest parallel <20deg partner); other-path = no same-layer partner within 3x pitch and no other-layer partner within dmax; classed by nearest same-layer partner distance; clear strip as E551 (clearance 0.15); scaled to pair lost mm. Informational."]
    (OUT / "wide.md").write_text("\n".join(L))
    print(json.dumps({"call": call, **{k: round(T[k]) for k in ks}}))
