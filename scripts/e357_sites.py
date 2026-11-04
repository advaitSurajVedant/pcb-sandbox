"""E357 step 1: plain rules for where a bus's via row goes. usage: e357_sites.py [workers]
Sites every 1 mm on the straight axis between the bundle's pin centres (designer-path proxy). Informational."""
import json, math, sys, types
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, ".")
src = open("scripts/e355_rows.py").read()
src = src.replace('"at": [round(cx, 1), round(cy, 1)]}', '"at": [round(cx, 1), round(cy, 1)], "ca": ca, "cb": cb, "nets": list(b["nets"])}')
E = types.ModuleType("e355x")
E.__dict__["__name__"] = "e355x"
sys.modules["e355x"] = E
exec(compile(src, "e355x", "exec"), E.__dict__)
OUT = Path("runs/builder/e357")
VIA, GAP = 0.8, 0.2


def board_sites(n):
    try:
        _, rows = E.one(n)
        if isinstance(rows, dict) or not rows:
            return n, []
        A = sys.modules["autopsy"]
        raw = A.parse_board(Path("runs/fixtures/%s/raw.kicad_pcb" % n))
        nets = raw["nets"]
        out = []
        for r in rows:
            mine = set(r["nets"])
            obs = []  # x1,y1,x2,y2,radius,layerclass (0 top, 1 other, 2 all)
            for p in raw["pads"]:
                if p[7] and nets[p[7]] in mine:
                    continue
                obs.append((p[0], p[1], p[0], p[1], max(p[2], p[3]) / 2, 2))
            for t in raw["tracks"]:
                if t[6] and nets[t[6]] in mine:
                    continue
                obs.append((t[0], t[1], t[2], t[3], t[4] / 2, 0 if t[5] == 0 else 1))
            for v in raw["vias"]:
                if v[4] and nets[v[4]] in mine:
                    continue
                obs.append((v[0], v[1], v[0], v[1], v[2] / 2, 2))
            O = np.array(obs) if obs else np.zeros((0, 6))
            ca, cb = r["ca"], r["cb"]
            L = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
            ux, uy = (cb[0] - ca[0]) / L, (cb[1] - ca[1]) / L
            need = (r["wires"] - 1) * r["pit"] + VIA + GAP
            offs = np.arange(-8, 8.01, 0.25)
            sites = []
            for k in range(int(L) + 1):
                t = min(float(k), L)
                cx, cy = ca[0] + ux * t, ca[1] + uy * t
                P = np.stack([cx - uy * offs, cy + ux * offs], 1)
                near = O
                if len(O):
                    m = (np.maximum(O[:, 0], O[:, 2]) > cx - 12) & (np.minimum(O[:, 0], O[:, 2]) < cx + 12) & \
                        (np.maximum(O[:, 1], O[:, 3]) > cy - 12) & (np.minimum(O[:, 1], O[:, 3]) < cy + 12)
                    near = O[m]
                feats = {}
                for lc, lab in ((None, "all"), (0, "top"), (1, "bot")):
                    S = near if lc is None else near[np.isin(near[:, 5], (lc, 2))]
                    free = np.ones(len(offs), bool)
                    if len(S):
                        ax, ay, bx, by, rad = (S[:, i][None, :] for i in range(5))
                        px, py = P[:, 0][:, None], P[:, 1][:, None]
                        dx, dy = bx - ax, by - ay
                        den = dx * dx + dy * dy
                        u = np.where(den > 0, ((px - ax) * dx + (py - ay) * dy) / np.where(den > 0, den, 1), 0).clip(0, 1)
                        d = np.hypot(px - (ax + u * dx), py - (ay + u * dy)) - rad
                        free = (d > VIA / 2 + GAP).all(1)
                    best = run = 0.0
                    for f in free:
                        run = run + 0.25 if f else 0.0
                        best = max(best, run)
                    feats["w_" + lab] = round(best, 2)
                pf = int(bool(len(near) and ((near[:, 5] == 2) & (np.hypot(near[:, 0] - cx, near[:, 1] - cy) < need / 2 + 1)).any()))
                sites.append({"t": round(t, 1), "d_pin": round(min(t, L - t), 1), "share": round(min(t, L - t) / L, 3),
                              "pad_field": pf, "room": int(feats["w_all"] >= need), "need": round(need, 2), "bends": 0, **feats,
                              "x": round(cx, 2), "y": round(cy, 2)})
            out.append({"board": n, "at": r["at"], "nvias": r["nvias"], "wires": r["wires"], "len": r["len"], "sites": sites})
        return n, out
    except Exception as e:
        return n, {"error": repr(e)[:200]}


def pick(sites, rule):
    if rule == "R1":
        return min(sites, key=lambda s: (s["d_pin"], s["t"]))
    if rule == "R2":
        ok = [s for s in sites if s["room"]]
        if ok:
            return min(ok, key=lambda s: (s["d_pin"], s["t"]))
    return min(sites, key=lambda s: (-s["w_all"], s["d_pin"], s["t"]))


def hit(r, s):
    return math.hypot(s["x"] - r["at"][0], s["y"] - r["at"][1]) <= 3.0


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    lay = {json.loads(l)["board"] for l in open("runs/builder/e346/lay/rows.jsonl") if l.strip()}
    sp = json.load(open("runs/builder/e076/splits.json"))
    names = sorted({n for k in ("train", "val") for n in sp[k]} | lay)
    names = [n for n in names if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists() and (E.PC / n / "unrouted.kicad_pcb").exists()]
    with ProcessPoolExecutor(workers) as ex:
        res = dict(ex.map(board_sites, names, chunksize=2))
    rows = [r for v in res.values() if isinstance(v, list) for r in v]
    errs = [v["error"] for v in res.values() if isinstance(v, dict)]
    with open(OUT / "sites.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    bs = sorted({r["board"] for r in rows})
    fold = {b: i % 5 for i, b in enumerate(bs)}
    lines = ["rows %d on %d boards (errors %d); lay boards with rows %d; sites on straight pin-centre axis; hit = site within 3 mm of row centre" % (
        len(rows), len(bs), len(errs), len(lay & set(bs)))]
    if errs:
        lines.append("first error: " + errs[0])
    orc = sum(any(hit(r, s) for s in r["sites"]) for r in rows) / len(rows)
    lines.append("oracle (any site within 3 mm): %.2f" % orc)
    best = (0, "")
    lr = [r for r in rows if r["board"] in lay]
    for rule, nm in (("R1", "nearest pins"), ("R2", "first with room"), ("R3", "widest")):
        def sc(rs):
            return sum(hit(r, pick(r["sites"], rule)) for r in rs) / max(1, len(rs))
        fo = [sc([r for r in rows if fold[r["board"]] == k]) for k in range(5)]
        lines.append("%s %s: pooled %.2f lay %.2f folds %s" % (rule, nm, sc(rows), sc(lr), " ".join("%.2f" % v for v in fo)))
        best = max(best, (min(sc(rows), sc(lr)), rule))
    lines.append("best %s min(pooled,lay) %.2f -> %s" % (best[1], best[0], "rule GO (no model)" if best[0] >= 0.60 else "model step 2"))
    open(OUT / "step1.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
