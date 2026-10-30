"""E221: where single nets cross bundles on designer boards, who changes layer. usage: e221_cross.py [max_boards] [workers]
Writes runs/builder/e221/<board>.json per board and summary.json; prints one JSON summary."""
import importlib.util, json, math, sys, random
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
R = 3.0
OUT = Path("runs/builder/e221")


def load():
    spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
    A = importlib.util.module_from_spec(spec)
    sys.modules["autopsy"] = A
    spec.loader.exec_module(A)
    return A


def inter(s, t):
    d = (s[2] - s[0]) * (t[3] - t[1]) - (s[3] - s[1]) * (t[2] - t[0])
    if abs(d) < 1e-9:
        return None
    u = ((t[0] - s[0]) * (t[3] - t[1]) - (t[1] - s[1]) * (t[2] - t[0])) / d
    v = ((t[0] - s[0]) * (s[3] - s[1]) - (t[1] - s[1]) * (s[2] - s[0])) / d
    if 0 <= u <= 1 and 0 <= v <= 1:
        return (s[0] + u * (s[2] - s[0]), s[1] + u * (s[3] - s[1]))
    return None


def cells(t, C):
    for gx in range(int(min(t[0], t[2]) // C), int(max(t[0], t[2]) // C) + 1):
        for gy in range(int(min(t[1], t[3]) // C), int(max(t[1], t[3]) // C) + 1):
            yield gx, gy


def one(n):
    f = OUT / (n + ".json")
    if f.exists():
        return n, json.load(open(f))
    A = load()
    inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
    des = Path("runs/fixtures/%s/raw.kicad_pcb" % n)
    try:
        bi = A.parse_board(inp)
        seg_in = A.ratsnest(bi, max_pads=5000)
        found = A.find_bundles(bi, str(inp), seg_in)
        res = {"board": n, "bundles": len(found), "crossings": [], "blens": []}
        if found:
            b = A.parse_board(des)
            names = b["nets"]
            bnets = set(x for fb in found for x in fb["nets"])
            tr_by = defaultdict(list)
            via_by = defaultdict(list)
            pad_by = defaultdict(list)
            for t in b["tracks"]:
                if names[t[6]]:
                    tr_by[names[t[6]]].append(t)
            for v in b["vias"]:
                if v[4] and names[v[4]]:
                    via_by[names[v[4]]].append(v)
            for p in b["pads"]:
                if p[7] and names[p[7]]:
                    pad_by[names[p[7]]].append(p)
            others = [nm for nm in tr_by if nm not in bnets and not A._is_power(nm)]
            C = 3.0
            grid = defaultdict(list)
            for nm in others:
                for t in tr_by[nm]:
                    for c in cells(t, C):
                        grid[c].append((nm, t))
            for bi_, fb in enumerate(found):
                L = sum(math.hypot(t[2] - t[0], t[3] - t[1]) for nm in fb["nets"] for t in tr_by.get(nm, [])) / max(1, len(fb["nets"]))
                hits = defaultdict(list)
                for nm in fb["nets"]:
                    for t in tr_by.get(nm, []):
                        seen = set()
                        for c in cells(t, C):
                            for on, o in grid.get(c, ()):
                                if id(o) in seen:
                                    continue
                                seen.add(id(o))
                                p = inter(t, o)
                                if p:
                                    hits[on].append((p, t, o))
                bp = [p for nm in fb["nets"] for p in pad_by.get(nm, [])]
                for on, lst in hits.items():
                    cl = []
                    for h in lst:
                        for c in cl:
                            if math.dist(c[0][0], h[0]) <= R:
                                c.append(h)
                                break
                        else:
                            cl.append([h])
                    for c in cl:
                        P, tb, ts = c[0]
                        lb, ls = tb[5], ts[5]
                        sv = any(math.dist((v[0], v[1]), P) <= R for v in via_by.get(on, []))
                        bv = any(math.dist((v[0], v[1]), P) <= R for nm in fb["nets"] for v in via_by.get(nm, []))
                        who = "both" if sv and bv else "single" if sv else "bundle" if bv else "neither"
                        sp = pad_by.get(on, [])
                        s_other = any(not (p[6] >> ls) & 1 for p in sp)
                        b_other = bool(bp) and sum(1 for p in bp if not (p[6] >> lb) & 1) * 2 >= len(bp)
                        res["crossings"].append({"bundle": bi_, "wires": fb["wires"], "net": on, "who": who,
                                                 "s_other": s_other, "b_other": b_other, "blen": round(L, 1),
                                                 "p": [round(P[0], 1), round(P[1], 1)]})
                res["blens"].append(round(L, 1))
        f.write_text(json.dumps(res))
        return n, res
    except Exception as e:
        return n, {"board": n, "error": str(e)[:200]}


def rule(c, k):
    if k == 1:
        return "single"
    if k == 2:   # narrower side: one wire vs the bundle's wires
        return "single" if c["wires"] > 1 else "bundle"
    if c["s_other"] and not c["b_other"]:
        return "single"
    if c["b_other"] and not c["s_other"]:
        return "bundle"
    return "single"


def summarize(rs):
    cr = [dict(c, board=r["board"]) for r in rs for c in r.get("crossings", [])]
    nb = sum(r.get("bundles", 0) for r in rs)
    L = sum(sum(r.get("blens", [])) for r in rs)
    out = {"boards": len(rs), "with_bundles": sum(1 for r in rs if r.get("bundles")), "bundles": nb, "crossings": len(cr),
           "per_bundle": round(len(cr) / nb, 2) if nb else None, "per_10mm": round(10 * len(cr) / L, 3) if L else None}
    out["who_share"] = {w: round(sum(1 for c in cr if c["who"] == w) / len(cr), 3) for w in ("single", "bundle", "both", "neither")} if cr else {}
    d = [c for c in cr if c["who"] in ("single", "bundle")]
    for k, nm in ((1, "rule1_single"), (2, "rule2_narrower"), (3, "rule3_pin_other_layer")):
        out[nm] = {"all": round(sum(1 for c in cr if rule(c, k) == c["who"]) / len(cr), 3) if cr else None,
                   "decided_only": round(sum(1 for c in d if rule(c, k) == c["who"]) / len(d), 3) if d else None}
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    sp = json.load(open("runs/builder/e076/splits.json"))
    names = [n for n in sp["train"] + sp["val"] + sp["test"] if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists()
             and (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]
    mx = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    if mx and mx < len(names):
        random.Random(1).shuffle(names)
        names = names[:mx]
    special = {"k": "karabas-nano_karabas-nano-revB", "p": "P8000_WDC_Emulator_P8000_WDC_Emulator"}
    for k in special.values():
        if k not in names:
            names.append(k)
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 16) as ex:
        res = dict(ex.map(one, names))
    ok = [r for r in res.values() if "error" not in r]
    summ = {"all": summarize(ok), "errors": len(res) - len(ok)}
    for tag, t in special.items():
        if t in res and "error" not in res[t]:
            s = summarize([res[t]])
            cn = {c["net"] for c in res[t]["crossings"]}
            s["crossing_nets"] = len(cn)
            s["e216_opens"] = {}
            for d in sorted(Path("runs/builder/e216").glob(tag + "_*")):
                a = d / "autopsy.json"
                if not a.exists():
                    continue
                ops = [o for o in json.load(open(a))["list"] if not o.get("power")]
                s["e216_opens"][d.name] = {"open_signal": len(ops), "on_crossing_nets": sum(1 for o in ops if o["net"] in cn)}
            summ[tag] = s
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ)[:3000])
