"""E543: lay each open bundle wire (Aleste, post-E538-finisher boards) beside its routed bundle neighbour.
usage: uv run python scripts/e543_stragglers.py   (offline; writes runs/builder/e543/{report.md,table.json,t<k>.kicad_pcb})"""
import heapq, importlib.util, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
from eval import drc

OUT = ROOT / "runs/builder/e543"
DES = ROOT / "runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb"
e539 = json.load(open(ROOT / "runs/builder/e539/table.json"))["rows"]
E539 = {(r["run"], r["net"], tuple(round(x, 1) for x in r["a"])): r["class"] for r in e539}


def pseg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - x1 - u * dx, py - y1 - u * dy)


def ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def segdist(s, t):
    a, b, c, d = (s[0], s[1]), (s[2], s[3]), (t[0], t[1]), (t[2], t[3])
    if ccw(a, c, d) * ccw(b, c, d) < 0 and ccw(a, b, c) * ccw(a, b, d) < 0:
        return 0.0
    return min(pseg(*a, *t[:4]), pseg(*b, *t[:4]), pseg(*c, *s[:4]), pseg(*d, *s[:4]))


def neighbour_path(b, net, pa, pb):
    """Dijkstra over the net's copper from a node at pad pa to one at pad pb: [(x, y, layer)] with layer changes as vias."""
    key = lambda x, y: (round(x, 2), round(y, 2))
    adj, pos = {}, {}
    def add(u, v, w, kind):
        adj.setdefault(u, []).append((v, w, kind)); adj.setdefault(v, []).append((u, w, kind))
    for t in b["tracks"]:
        if t[6] != net: continue
        u, v = (*key(t[0], t[1]), t[5]), (*key(t[2], t[3]), t[5])
        pos[u] = (t[0], t[1]); pos[v] = (t[2], t[3])
        add(u, v, math.hypot(t[2] - t[0], t[3] - t[1]), ("t", t[4]))
    for v in b["vias"]:
        if v[4] != net: continue
        ls = [i for i in range(len(b["layers"])) if v[5] >> i & 1]
        for i in range(len(ls) - 1):
            u, w = (*key(v[0], v[1]), ls[i]), (*key(v[0], v[1]), ls[i + 1])
            pos[u] = pos[w] = (v[0], v[1])
            add(u, w, 1.0, ("v", v[2], v[3]))
    for p in b["pads"]:
        if p[7] != net: continue
        inn = [n for n, q in pos.items() if abs(q[0] - p[0]) <= p[2] / 2 + 0.1 and abs(q[1] - p[1]) <= p[3] / 2 + 0.1 and (p[6] >> n[2] & 1)]
        for i in range(len(inn)):
            for j in range(i + 1, len(inn)):
                if inn[i][2] != inn[j][2]: add(inn[i], inn[j], 1.0, ("v", 1.0, 0.5))
    def near(p):
        best = [n for n, q in pos.items() if abs(q[0] - p[0]) <= p[2] / 2 + 0.1 and abs(q[1] - p[1]) <= p[3] / 2 + 0.1 and (p[6] >> n[2] & 1)]
        return best
    S, T = near(pa), set(near(pb))
    if not S or not T: return None
    dist = {s: 0 for s in S}; prev = {}; h = [(0, s) for s in S]
    while h:
        d, u = heapq.heappop(h)
        if d > dist.get(u, 1e18): continue
        if u in T:
            path = [u]
            while path[-1] in prev: path.append(prev[path[-1]][0])
            path.reverse()
            return [(pos[n], n[2], prev_kind) for n, prev_kind in zip(path, [None] + [prev[n][1] for n in path[1:]])]
        for v, w, kind in adj.get(u, []):
            if d + w < dist.get(v, 1e18):
                dist[v] = d + w; prev[v] = (u, kind); heapq.heappush(h, (d + w, v))
    return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    table, summ = [], {}
    for run in (1, 2, 3):
        base = ROOT / f"runs/builder/e538/Aleste-520EX-t{run}"
        final, inp = base / "final.kicad_pcb", base / "input.kicad_pcb"
        res = A.autopsy(final, inp, DES, kicad=True)
        clr = res["rules"]["clearance"]
        b = A.parse_board(final); bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        nid = {n: i for i, n in enumerate(b["nets"])}
        bundles_of = {}
        for k, f in enumerate(found):
            for n in f["nets"]: bundles_of.setdefault(n, []).append(k)
        opens = res["list"]
        openset = {o["net"] for o in opens}
        obst_t = [t for t in b["tracks"]]
        obst_v = [v for v in b["vias"]]
        new_t, new_v = [], []
        base_drc = drc.run(final, rules_from=inp)
        nb = 0
        for o in opens:
            row = {"run": run, "net": o["net"], "class": o["class"], "e539": E539.get((run, o["net"], tuple(round(x, 1) for x in o["a"]))), "a": o["a"], "b": o["b"]}
            ks = bundles_of.get(o["net"])
            row["bundle"] = ks[0] if ks else None
            if not ks:
                row["why"] = "not in a bundle"; table.append(row); continue
            nb += 1
            me = nid[o["net"]]
            def pad_at(pt, net):
                c = [p for p in b["pads"] if p[7] == net and math.hypot(p[0] - pt[0], p[1] - pt[1]) < 0.3]
                return min(c, key=lambda p: math.hypot(p[0] - pt[0], p[1] - pt[1])) if c else None
            sa, sb = pad_at(o["a"], me), pad_at(o["b"], me)
            if not sa or not sb:
                row["why"] = "open end is not a pad"; table.append(row); continue
            done, why = False, "no routed neighbour"
            for k in ks:
                seq = found[k]["nets"]; i = seq.index(o["net"])
                cands = sorted([j for j in range(len(seq)) if j != i and abs(j - i) <= 2], key=lambda j: abs(j - i))
                for j in cands:
                    nn = seq[j]
                    if nn in openset: continue
                    n = nid[nn]
                    na = [p for p in b["pads"] if p[7] == n]
                    pa = min((p for p in na), key=lambda p: math.hypot(p[0] - sa[0], p[1] - sa[1]), default=None)
                    pb = min((p for p in na), key=lambda p: math.hypot(p[0] - sb[0], p[1] - sb[1]), default=None)
                    if not pa or not pb or pa is pb: continue
                    if math.hypot(pa[0] - sa[0], pa[1] - sa[1]) > 10 or math.hypot(pb[0] - sb[0], pb[1] - sb[1]) > 10: continue
                    path = neighbour_path(b, n, pa, pb)
                    if not path: why = "neighbour %s: no copper path between its pads" % nn; continue
                    dA = (sa[0] - pa[0], sa[1] - pa[1]); dB = (sb[0] - pb[0], sb[1] - pb[1])
                    # cumulative length fraction for the blend of the two end offsets
                    cum = [0.0]
                    for q, r in zip(path, path[1:]):
                        cum.append(cum[-1] + math.hypot(q[0][0] - r[0][0], q[0][1] - r[0][1]))
                    tot = cum[-1] or 1.0
                    pts = []
                    for (p, ly, kind), c in zip(path, cum):
                        u = c / tot
                        pts.append(((p[0] + (1 - u) * dA[0] + u * dB[0], p[1] + (1 - u) * dA[1] + u * dB[1]), ly, kind))
                    if not (sa[6] >> pts[0][1] & 1) or not (sb[6] >> pts[-1][1] & 1):
                        why = "neighbour %s starts/ends on a layer our pad lacks" % nn; continue
                    ts, vs = [], []
                    for (p, ly, kind), (q, ly2, _k) in zip(pts, pts[1:]):
                        if ly == ly2:
                            w = max(x[4] for x in b["tracks"] if x[6] == n)
                            ts.append([p[0], p[1], q[0], q[1], kind[1] if kind and kind[0] == "t" else w, ly, me])
                        else:
                            kk = [x for x in path if x[2] and x[2][0] == "v"]
                            vs.append([p[0], p[1], kk[0][2][1] if kk else 1.0, kk[0][2][2] if kk else 0.5, me, (1 << ly) | (1 << ly2)])
                    # tracks[...] of the neighbour: fix the widths from the segment itself
                    for t_ in ts: t_[4] = min(t_[4], 0.4) if t_[4] else 0.2
                    block = None
                    for s in ts:
                        for t in obst_t + new_t:
                            if t[6] == me or t[5] != s[5]: continue
                            if segdist(s, t) - s[4] / 2 - t[4] / 2 < clr: block = b["nets"][t[6]]; break
                        if block: break
                        for v in obst_v + new_v:
                            if v[4] == me: continue
                            if pseg(v[0], v[1], *s[:4]) - s[4] / 2 - v[2] / 2 < clr: block = b["nets"][v[4]] or "(via)"; break
                        if block: break
                        for p in b["pads"]:
                            if p[7] == me or not (p[6] >> s[5] & 1): continue
                            dx = max(abs(p[0] - (s[0] + s[2]) / 2) - abs(s[2] - s[0]) / 2 - p[2] / 2, 0)
                            dy = max(abs(p[1] - (s[1] + s[3]) / 2) - abs(s[3] - s[1]) / 2 - p[3] / 2, 0)
                            if dx == 0 and dy == 0 or math.hypot(dx, dy) - s[4] / 2 < clr:
                                # exact: distance from pad rect to segment via sampling
                                d = min(math.hypot(max(abs(p[0] - (s[0] + (s[2] - s[0]) * f)) - p[2] / 2, 0), max(abs(p[1] - (s[1] + (s[3] - s[1]) * f)) - p[3] / 2, 0))
                                        for f in [i / 20 for i in range(21)])
                                if d - s[4] / 2 < clr: block = b["nets"][p[7]] if p[7] else "(pad no net)"; break
                        if block: break
                    if not block:
                        for v in vs:
                            for t in obst_t + new_t:
                                if t[6] == me: continue
                                if pseg(v[0], v[1], *t[:4]) - t[4] / 2 - v[2] / 2 < clr: block = b["nets"][t[6]]; break
                            for w2 in obst_v + new_v:
                                if w2[4] != me and math.hypot(v[0] - w2[0], v[1] - w2[1]) - w2[2] / 2 - v[2] / 2 < clr: block = b["nets"][w2[4]] or "(via)"; break
                            for p in b["pads"]:
                                if p[7] == me: continue
                                dx = max(abs(v[0] - p[0]) - p[2] / 2, 0); dy = max(abs(v[1] - p[1]) - p[3] / 2, 0)
                                if math.hypot(dx, dy) - v[2] / 2 < clr: block = b["nets"][p[7]] if p[7] else "(pad no net)"; break
                            if block: break
                    row.update({"neighbour": nn, "nb_dist": abs(j - i), "dA": [round(x, 2) for x in dA], "dB": [round(x, 2) for x in dB], "vias": len(vs)})
                    if block:
                        why = "offset path blocked by %s" % block; continue
                    new_t += ts; new_v += vs; done = True; row["why"] = "laid beside %s" % nn; break
                if done: break
            row["closed"] = done
            if not done: row.setdefault("why", why); row["why"] = why if "laid" not in row.get("why", "") else row["why"]
            table.append(row)
        # write the board
        txt = final.read_text()
        add = []
        L = b["layers"]
        for s in new_t:
            add.append('\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(width %.3f)\n\t\t(layer "%s")\n\t\t(net %d)\n\t)\n' % (s[0], s[1], s[2], s[3], s[4], L[s[5]], s[6]))
        for v in new_v:
            add.append('\t(via\n\t\t(at %.4f %.4f)\n\t\t(size %.3f)\n\t\t(drill %.3f)\n\t\t(layers "%s" "%s")\n\t\t(net %d)\n\t)\n' % (v[0], v[1], v[2], v[3], L[0], L[-1], v[4]))
        i = txt.rstrip().rfind(")")
        outp = OUT / f"t{run}.kicad_pcb"
        outp.write_text(txt[:i] + "".join(add) + txt[i:])
        for ext in (".kicad_pro", ".kicad_dru"):
            src = inp.with_suffix(ext)
            if src.exists(): (OUT / f"t{run}{ext}").write_text(src.read_text())
        after = drc.run(outp, rules_from=inp)
        closed = sum(1 for r in table if r["run"] == run and r.get("closed"))
        summ[f"t{run}"] = {"opens": len(opens), "bundle_opens": nb, "closed_by_my_check": closed,
                           "drc_before": {k: base_drc[k] for k in ("errors", "shorts", "unconnected", "by_type")},
                           "drc_after": {k: after[k] for k in ("errors", "shorts", "unconnected", "by_type")},
                           "kicad_project_beside": (inp.with_suffix(".kicad_pro")).exists()}
        print("t%d" % run, json.dumps({k: v for k, v in summ[f"t{run}"].items() if k not in ("drc_before", "drc_after")}),
              "unc", base_drc["unconnected"], "->", after["unconnected"], "err", base_drc["errors"], "->", after["errors"], "shorts", after["shorts"])
    json.dump({"summary": summ, "rows": table}, open(OUT / "table.json", "w"), indent=1)
    Lm = ["# E543 report (builder, informational)", "", "Aleste post-finisher boards (runs/builder/e538/*/final). Neighbour = routed bundle net within +-2 places (same bundle, pads within 4 mm of the straggler's), path copied with the pin-offset blended end to end, vias copied, own clearance check then Referee DRC (eval.drc.run, rules_from=input).", ""]
    for t, s in summ.items():
        Lm.append(f"- {t}: bundle opens {s['bundle_opens']}/{s['opens']}, closed by my check {s['closed_by_my_check']}; DRC unconnected {s['drc_before']['unconnected']}->{s['drc_after']['unconnected']}, errors {s['drc_before']['errors']}->{s['drc_after']['errors']}, shorts {s['drc_after']['shorts']}; by_type after {s['drc_after']['by_type']}")
    Lm += ["", "| run | net | bundle | class | e539 | nb dist | closed | why / blocking |", "|--|--|--|--|--|--|--|--|"]
    for r in table:
        if r["bundle"] is None: continue
        Lm.append(f"| t{r['run']} | {r['net']} | {r['bundle']} | {r['class']} | {r['e539']} | {r.get('nb_dist','')} | {'y' if r.get('closed') else 'n'} | {r.get('why','')} |")
    (OUT / "report.md").write_text("\n".join(Lm) + "\n")


main()
