import importlib.util, json, math, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
out = Path("runs/builder/e550"); out.mkdir(parents=True, exist_ok=True)
DIRS = ["runs/autopsy/fr-keepout@v71-e14-t1/dev-v2-rs2", "runs/autopsy/fr-keepout@v71-e14-q1/dev-v2-rs2"]
CLR, VIA_D = 0.2, 0.8


def pseg(px, py, s):
    dx, dy = s[2] - s[0], s[3] - s[1]
    L2 = dx * dx + dy * dy
    t = 0 if L2 < 1e-12 else max(0, min(1, ((px - s[0]) * dx + (py - s[1]) * dy) / L2))
    return math.hypot(px - s[0] - t * dx, py - s[1] - t * dy)


def cr(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def seg_seg(a, b):
    p1, p2, p3, p4 = a[:2], a[2:4], b[:2], b[2:4]
    if cr(p1, p2, p3) * cr(p1, p2, p4) < 0 and cr(p3, p4, p1) * cr(p3, p4, p2) < 0:
        return 0.0
    return min(pseg(*p1, b), pseg(*p2, b), pseg(*p3, a), pseg(*p4, a))


def pass_under(o, kb, found, tr, vias, br, nm, nl):
    B = set(found[kb]["nets"])
    line = (*o["a"], *o["b"])
    near = [t for t in tr if t[6] in B and seg_seg(line, t[:4]) < 0.5]
    if not near:
        return False, None
    lay = max({t[5] for t in near}, key=lambda L: sum(1 for t in near if t[5] == L))
    stretch = [t for t in near if t[5] == lay]
    width = round(len({t[6] for t in near}) * max(found[kb]["pitch_a"], found[kb]["pitch_b"]), 2)
    for L2 in range(nl):
        if L2 == lay:
            continue
        bad = False
        for t in stretch:
            for u in tr:
                if u[5] == L2 and u[6] not in B and seg_seg(t[:4], u[:4]) < CLR + (t[4] + u[4]) / 2:
                    bad = True; break
            if bad:
                break
            for v in vias:
                if v[3] not in B and pseg(v[0], v[1], t[:4]) < CLR + v[2] / 2 + t[4] / 2:
                    bad = True; break
            if bad:
                break
            L = math.hypot(t[2] - t[0], t[3] - t[1]) or 1e-9
            ux, uy = (t[2] - t[0]) / L, (t[3] - t[1]) / L
            for (px, py, sg) in ((t[0], t[1], -1), (t[2], t[3], 1)):
                qx, qy = px + sg * ux, py + sg * uy
                for u in tr:
                    if u[6] not in B and pseg(qx, qy, u[:4]) < CLR + VIA_D / 2 + u[4] / 2:
                        bad = True; break
                if bad:
                    break
                for p in br["pads"]:
                    if p[7] is not None and p[7] >= 0 and nm[p[7]] in B:
                        continue
                    if abs(qx - p[0]) < p[2] / 2 + VIA_D / 2 + CLR and abs(qy - p[1]) < p[3] / 2 + VIA_D / 2 + CLR:
                        bad = True; break
                if bad:
                    break
            if bad:
                break
        if not bad:
            return True, width
    return False, width


rows = []
boardsum = {}
for D in DIRS:
    for f in sorted(Path(D).glob("pcbench__*.json")):
        aj = json.load(open(f))
        short = f.stem.replace("pcbench__", "")
        inp, rt, des = aj["input"], aj["routed"], aj["designer"]
        bi = A.parse_board(Path(inp))
        seg = A.ratsnest(bi, max_pads=5000)
        found = A.find_bundles(bi, inp, seg)
        br = A.parse_board(Path(rt))
        bd = A.parse_board(Path(des))
        rep = A.bundle_report(br, bd, bi, inp, seg, limit=len(found))
        netb = {}
        for k, x in enumerate(found):
            for n in x["nets"]:
                netb.setdefault(n, []).append(k)
        nm, dnm = br["nets"], bd["nets"]
        dvia = {}
        for v in bd["vias"]:
            dvia[dnm[v[4]]] = dvia.get(dnm[v[4]], 0) + 1
        dlay = {}
        for t in bd["tracks"]:
            dlay.setdefault(dnm[t[6]], set()).add(t[5])
        tr = [(t[0], t[1], t[2], t[3], t[4], t[5], nm[t[6]]) for t in br["tracks"]]
        vias = [(v[0], v[1], v[2], nm[v[4]]) for v in br["vias"]]
        nl = len(br["layers"])
        boardsum[short] = {"score": rep.get("score"), "opens": len(aj["list"]), "bundles": len(found)}
        for o in aj["list"]:
            r = {"board": short, "net": o["net"], "class": o["class"], "in_bundle": o["net"] in netb,
                 "des_layer_change": dvia.get(o["net"], 0) > 0 or len(dlay.get(o["net"], ())) > 1}
            cnt = {}
            for bn in o["blockers"]:
                for k in netb.get(bn, ()):
                    cnt[k] = cnt.get(k, 0) + 1
            kb = max(cnt, key=cnt.get) if cnt else None
            r["block_bundle"] = kb is not None and cnt[kb] >= 2
            r["pass_under"] = None
            if r["block_bundle"]:
                ok, w = pass_under(o, kb, found, tr, vias, br, nm, nl)
                r["pass_under"], r["width_mm"] = ok, w
            rows.append(r)
json.dump({"rows": rows, "boards": boardsum}, open(out / "all.json", "w"))
tab = {}
for r in rows:
    d = tab.setdefault((r["board"], r["class"]), [0] * 6)
    d[0] += 1; d[1] += r["in_bundle"]; d[2] += r["block_bundle"]
    d[3] += (r["in_bundle"] or r["block_bundle"]); d[4] += bool(r["pass_under"]); d[5] += r["des_layer_change"]
print("board class opens net_in blk_bundle reach pass_under des_lc")
for k, d in sorted(tab.items()):
    print(*k, *d)
print("TOTAL", len(rows), "reach", sum(1 for r in rows if r["in_bundle"] or r["block_bundle"]),
      "net_in", sum(r["in_bundle"] for r in rows), "blk", sum(r["block_bundle"] for r in rows),
      "pass_under", sum(bool(r["pass_under"]) for r in rows))
print({k: v["score"] for k, v in boardsum.items()})
