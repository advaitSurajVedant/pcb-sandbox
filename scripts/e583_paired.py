"""E583: pair opens ours-alone v designer layouts on 3 boards; offline, no routing.
Reads runs/e583/{ours,des}_<board>.json (autopsy board --json), writes runs/e583/paired.json + paired.md."""
import importlib.util, json, math, random
from collections import Counter, defaultdict
from pathlib import Path

s = importlib.util.spec_from_file_location("ap", "tools/autopsy.py")
ap = importlib.util.module_from_spec(s); s.loader.exec_module(ap)

BOARDS = ["bobc_matrix_clock", "OpenHardwareExG_Shield_OpenHardwareExG_Shield", "kitspace_120-channel-test-board"]
ROOT = {"ours": "runs/e581/out/r1", "des": "runs/e580/out/r1"}


def footprints(path):
    tree = ap.sexpr(ap.read(path))
    out = {}
    for node in tree:
        if not isinstance(node, list) or not node or node[0] not in ("footprint", "module"):
            continue
        at = ap.child(node, "at") or ["at", 0, 0]
        fx, fy, fa = ap.f(at[1]), ap.f(at[2]), ap.f(at[3]) if len(at) > 3 else 0.0
        ref = ""
        for p in ap.children(node, "property"):
            if len(p) >= 3 and p[1] == "Reference":
                ref = str(p[2])
        for t in ap.children(node, "fp_text"):
            if len(t) >= 3 and t[1] == "reference":
                ref = str(t[2])
        L = ap.child(node, "layer")
        pads = []
        for pad in ap.children(node, "pad"):
            if len(pad) < 4:
                continue
            pat = ap.child(pad, "at") or ["at", 0, 0]
            dx, dy = ap.rot(ap.f(pat[1]), ap.f(pat[2]), fa)
            pads.append((str(pad[1]), round(fx + dx, 4), round(fy + dy, 4)))
        if ref:
            out[ref] = {"x": fx, "y": fy, "rot": fa % 360, "side": str(L[1]) if L else "?", "pads": pads}
    return out


def load(tag, board):
    d = Path(ROOT[tag]) / board
    fps = footprints(d / "placed.kicad_pcb")
    b = ap.parse_board(d / "placed.kicad_pcb")
    # map pad position -> (ref, number)
    where = {}
    for ref, fp in fps.items():
        for num, x, y in fp["pads"]:
            where.setdefault((round(x, 3), round(y, 3)), []).append((ref, num))
    a = json.loads(Path(f"runs/e583/{tag}_{board}.json").read_text())
    return fps, b, where, a


def who(where, x, y):
    for dx in (0, 0.001, -0.001):
        for dy in (0, 0.001, -0.001):
            r = where.get((round(x + dx, 3), round(y + dy, 3)))
            if r:
                return r[0][0]
    best, bd = None, 1e9
    for (px, py), r in where.items():
        dd = abs(px - x) + abs(py - y)
        if dd < bd:
            best, bd = r[0][0], dd
    return best


def main():
    res = {}
    md = ["# E583 paired opens: ours alone v designer layout (same required connections)\n"]
    for board in BOARDS:
        fo, bo, wo, ao = load("ours", board)
        fd, bd_, wd, ad = load("des", board)
        # per net opens
        no = defaultdict(list); nd = Counter()
        for it in ao["list"]:
            no[it["net"]].append(it)
        for it in ad["list"]:
            nd[it["net"]] += 1
        ours_only = []  # (open item, weight)
        both = designer_only = 0
        for net, items in no.items():
            k, dk = len(items), nd.get(net, 0)
            ex = max(0, k - dk)
            both += min(k, dk)
            for it in items:
                ours_only.append((it, ex / k))
        designer_only = sum(max(0, c - len(no.get(n, []))) for n, c in nd.items())
        n_oo = sum(w for _, w in ours_only)
        # MST connections of our placement (unrouted): share of connections per part
        rat = ap.ratsnest(ap.parse_board(Path(ROOT["ours"]) / board / "placed.kicad_pcb"), max_pads=5000)
        conn = Counter()
        for r_ in rat:
            conn[who(wo, r_[0], r_[1])] += 1; conn[who(wo, r_[2], r_[3])] += 1
        tot_conn_end = sum(conn.values())
        end_oo = Counter(); cause_oo = Counter(); cause_part = defaultdict(Counter)
        for it, w in ours_only:
            if w <= 0:
                continue
            pa, pb = who(wo, *it["a"]), who(wo, *it["b"])
            end_oo[pa] += w; end_oo[pb] += w
            cause_oo[it["class"]] += w
            cause_part[pa][it["class"]] += w; cause_part[pb][it["class"]] += w
        tot_end = sum(end_oo.values())
        top = [p for p, _ in end_oo.most_common(5)]
        share_open = sum(end_oo[p] for p in top) / tot_end
        share_conn = sum(conn[p] for p in top) / tot_conn_end
        # null: draw n_oo connections uniformly at random from the MST edges, top-5 endpoint share
        ends = [(who(wo, r_[0], r_[1]), who(wo, r_[2], r_[3])) for r_ in rat]
        random.seed(1); nulls = []
        for _ in range(300):
            c = Counter()
            for e in random.sample(ends, min(len(ends), round(n_oo))):
                c[e[0]] += 1; c[e[1]] += 1
            nulls.append(sum(v for _, v in c.most_common(5)) / sum(c.values()))
        null_mean = sum(nulls) / len(nulls)
        # part features
        offs = [(fo[r]["x"] - fd[r]["x"], fo[r]["y"] - fd[r]["y"]) for r in fo if r in fd]
        mx = sorted(o[0] for o in offs)[len(offs) // 2]; my = sorted(o[1] for o in offs)[len(offs) // 2]
        def near(f, r):
            return sum(1 for q in f if q != r and math.hypot(f[q]["x"] - f[r]["x"], f[q]["y"] - f[r]["y"]) <= 3.0)
        # open rate of part: opens (ours/designer) touching it per its MST connection
        dopen = Counter()
        for it in ad["list"]:
            dopen[who(wd, *it["a"])] += 1; dopen[who(wd, *it["b"])] += 1
        oopen = Counter()
        for it in ao["list"]:
            oopen[who(wo, *it["a"])] += 1; oopen[who(wo, *it["b"])] += 1
        parts = []
        for p in top:
            if p not in fd:
                parts.append({"ref": p, "note": "not on designer"}); continue
            offx, offy = fo[p]["x"] - fd[p]["x"], fo[p]["y"] - fd[p]["y"]
            parts.append({"ref": p, "ours_only_endpoints": round(end_oo[p], 1), "share_conn": round(conn[p] / tot_conn_end, 3),
                          "open_rate_ours": round(oopen[p] / max(1, conn[p]), 2), "open_rate_des": round(dopen[p] / max(1, conn[p]), 2),
                          "offset_mm": round(math.hypot(offx, offy), 1), "offset_after_median_mm": round(math.hypot(offx - mx, offy - my), 1),
                          "rot_ours": fo[p]["rot"], "rot_des": fd[p]["rot"], "side_ours": fo[p]["side"], "side_des": fd[p]["side"],
                          "near3_ours": near(fo, p), "near3_des": near(fd, p), "causes": dict(cause_part[p])})
        res[board] = {"opens_ours": len(ao["list"]), "opens_des": len(ad["list"]), "ours_only": round(n_oo, 1), "both": both,
                      "designer_only": designer_only, "ours_only_by_cause": {k: round(v, 1) for k, v in cause_oo.items()},
                      "top5": top, "top5_share_ours_only": round(share_open, 3), "top5_share_conn": round(share_conn, 3),
                      "excess_pts": round(100 * (share_open - share_conn), 1), "null_top5_share_mean": round(null_mean, 3),
                      "excess_over_null_pts": round(100 * (share_open - null_mean), 1),
                      "median_layout_shift_mm": [round(mx, 1), round(my, 1)], "parts": parts,
                      "ratsnest_edges": len(rat)}
        r = res[board]
        md.append(f"## {board}\nopens ours {r['opens_ours']} v designer {r['opens_des']}; per net: ours-only {r['ours_only']}, both {both}, designer-only {designer_only}")
        md.append(f"ours-only by cause: {r['ours_only_by_cause']}")
        md.append(f"top5 {top}: share of ours-only endpoints {share_open:.0%} v share of connections {share_conn:.0%} -> excess {r['excess_pts']} pts (null from random draws {null_mean:.0%}: {r['excess_over_null_pts']} pts); registered check >=60%: {'FIRES' if share_open >= .6 else 'no'}")
        md.append(f"median layout shift ours-designer {r['median_layout_shift_mm']} mm")
        md.append("| part | ours-only ends | conn share | open rate ours/des | offset mm (after median) | rot o/d | side o/d | near3 o/d |\n|---|---|---|---|---|---|---|---|")
        for p in parts:
            if "note" in p:
                md.append(f"| {p['ref']} | {p['note']} |||||||"); continue
            md.append(f"| {p['ref']} | {p['ours_only_endpoints']} | {p['share_conn']} | {p['open_rate_ours']}/{p['open_rate_des']} | {p['offset_mm']} ({p['offset_after_median_mm']}) | {p['rot_ours']:.0f}/{p['rot_des']:.0f} | {p['side_ours'][0]}/{p['side_des'][0]} | {p['near3_ours']}/{p['near3_des']} |")
        md.append("")
    exc = [res[b]["excess_pts"] for b in BOARDS]
    word = "CONCENTRATED" if sum(e >= 20 for e in exc) >= 2 else ("DIFFUSE" if all(e < 20 for e in exc) else "MIXED")
    res["_word"] = word; res["_excess"] = exc
    md.insert(1, f"WORD: **{word}** (excess pts per board {exc}; rule: CONCENTRATED if >=2 of 3 boards >=20)\n")
    Path("runs/e583/paired.json").write_text(json.dumps(res, indent=1))
    Path("runs/e583/paired.md").write_text("\n".join(md))
    print(word, exc)


if __name__ == "__main__":
    main()
