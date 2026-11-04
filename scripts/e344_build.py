"""E344 step 1: fan-out windows from designers' boards + plain baselines (rule, our search with E343_PADFIX=1).
usage: /usr/bin/python3 scripts/e344_build.py [workers] [limit]   (needs pcbnew for the search baseline)
Writes runs/builder/e344/data/<board>.npz (x float16 (n,C,H,W), y (n,K,2), tv (n,), meta json) and rows.jsonl (baseline results)."""
import os, sys, json, math, importlib.util
os.environ["E343_PADFIX"] = "1"; os.environ["E338_EXACT"] = "1"
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/e344"
MODELS = "--models" in sys.argv; sys.argv = [a for a in sys.argv if a != "--models"]   # E344 step 6: pad-pass / within-0.2 of the two trained models on val boards -> rows_model.jsonl
ROWS_ONLY = "--rows-only" in sys.argv or MODELS; sys.argv = [a for a in sys.argv if a != "--rows-only"]   # only the exit-rule rows -> rows_exit.jsonl, data/ untouched
from router.learn import e344_windows as Wn


NETS = {}
if MODELS:
    import torch
    from router.learn import e344_fanout as F
    for t in ("ribbon", "exit"):
        ck = torch.load(ROOT / "runs/builder/e344/job" / (t + ".pt"), map_location="cpu")
        NETS[t] = F.Net(); NETS[t].load_state_dict(ck["state"]); NETS[t].eval()


def load_ap():
    spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
    return A


def designer_path(segs, org, nu, layers_ok):
    """follow the net's designer copper from the pin: returns window-coordinate polyline clipped to the window, layer, width, or None"""
    cur = np.array(org, float)
    used, pts, layer, width = set(), [cur.copy()], None, 0.2
    for _ in range(40):
        best, bd = None, -9
        for k, s in enumerate(segs):
            if k in used:
                continue
            for a, b in ((s[0:2], s[2:4]), (s[2:4], s[0:2])):
                if math.hypot(a[0] - cur[0], a[1] - cur[1]) < (0.15 if len(pts) == 1 else 0.02):
                    if len(pts) == 1 and not (s[5] in layers_ok):
                        continue
                    d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d) or 1e-9
                    sc = (d[0] * nu[0] + d[1] * nu[1]) / L + (0.01 if layer is None or s[5] == layer else -0.5)
                    if sc > bd:
                        best, bd = (k, np.array(b), s), sc
        if best is None:
            break
        k, nxt, s = best
        if layer is None:
            layer, width = s[5], s[4]
        elif s[5] != layer:
            break
        used.add(k); pts.append(nxt); cur = nxt
        w = Wn.to_win(org, nu, pts)
        if w[-1][0] >= Wn.U1:
            break
    if len(pts) < 2:
        return None
    w = Wn.to_win(org, nu, pts)
    # clip at the window: first point outside u<=U1 or |v|>V
    out = [w[0]]
    for a, b in zip(w[:-1], w[1:]):
        if abs(b[1]) > Wn.V or b[0] > Wn.U1:
            # cut the segment at u=U1 or |v|=V
            t = 1.0
            if b[0] > Wn.U1: t = min(t, (Wn.U1 - a[0]) / (b[0] - a[0] + 1e-12))
            if abs(b[1]) > Wn.V: t = min(t, (math.copysign(Wn.V, b[1]) - a[1]) / (b[1] - a[1] + 1e-12))
            out.append(a + (b - a) * max(t, 0)); break
        out.append(b)
    return np.array(out), layer, width


def one(n):
    f = OUT / "data" / (n + ".npz")
    try:
        A = load_ap()
        L = None
        inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
        bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        if not found:
            return n, {"windows": 0}
        raw = A.parse_board(ROOT / "runs/fixtures" / n / "raw.kicad_pcb")
        by = {}
        for s in raw["tracks"]:
            by.setdefault(raw["nets"][s[6]], []).append([s[0], s[1], s[2], s[3], s[4], s[5]])
        pads = bi["pads"]
        P = np.array([[p[0], p[1]] for p in pads]) if pads else np.zeros((0, 2))
        keep = [(v[0], v[1], v[2] / 2 + 0.2) for v in bi["vias"] if v[4]] + []
        edges = bi["edges"]
        if not MODELS:
            import router.fr_keepout.lane_ribbon_lay as LL
        if not MODELS:
            LL.G = Wn.G
        xs, ys, tvs, rows, meta = [], [], [], [], []
        ends_all = [tuple(e) for b in found for e in b["ends_a"] + b["ends_b"]]
        seen = set()
        for bi_, b in enumerate(found):
            for side, other in (("ends_a", "ends_b"), ("ends_b", "ends_a")):
                E = np.array(b[side], float); O = np.array(b[other], float)
                if len(E) < 3:
                    continue
                ctr = E.mean(0)
                ax = np.linalg.pca if False else None
                # row axis: principal direction
                u_, s_, vt = np.linalg.svd(E - ctr, full_matrices=False)
                axis = vt[0]
                nrm = np.array([-axis[1], axis[0]])
                if (O.mean(0) - ctr) @ nrm < 0:
                    nrm = -nrm
                nu = (float(nrm[0]), float(nrm[1]))
                nv = np.array([-nu[1], nu[0]])
                lat = (E - ctr) @ nv
                order = np.argsort(lat)
                sp = np.diff(np.sort(lat))
                p_this = float(np.median(sp)) if len(sp) else 0.0
                lat_o = np.sort((O - O.mean(0)) @ nv) if len(O) else lat
                sp_o = np.diff(lat_o)
                p_o = float(np.median(np.abs(sp_o))) if len(sp_o) else p_this
                p_lane = min(p for p in (p_this, p_o) if p > 0.05) if max(p_this, p_o) > 0.05 else p_this
                for k in range(len(E)):
                    org = (float(E[k][0]), float(E[k][1]))
                    if (round(org[0], 2), round(org[1], 2)) in seen:
                        continue
                    seen.add((round(org[0], 2), round(org[1], 2)))
                    d = np.hypot(P[:, 0] - org[0], P[:, 1] - org[1]) if len(P) else np.array([9.0])
                    j = int(d.argmin())
                    if d[j] > 0.3:
                        continue
                    net = pads[j][7]
                    if not net or A._is_power(bi["nets"][net]):
                        continue
                    lm = pads[j][6]
                    lay_ok = {i for i in range(len(bi["layers"])) if lm >> i & 1}
                    dp = designer_path(by.get(bi["nets"][net], []), (pads[j][0], pads[j][1]), nu, lay_ok)
                    if dp is None:
                        continue
                    path, layer, width = dp
                    if path[:, 0].max() < 2.5 or width > 1.0:
                        continue                                  # label does not reach the far side of the window
                    tv = float(lat[k] * (p_lane / p_this - 1.0)) if p_this > 0.05 else 0.0
                    tv = float(np.clip(tv, -Wn.V + 0.2, Wn.V - 0.2))
                    near = [pp for pp in pads if math.hypot(pp[0] - org[0], pp[1] - org[1]) < 5 + max(pp[2], pp[3]) and pp[6] >> layer & 1]
                    own = [pp for pp in near if pp[7] == net]
                    nbset = {(round(e[0], 1), round(e[1], 1)) for e in ends_all}
                    nb = [pp for pp in near if pp[7] != net and (round(pp[0], 1), round(pp[1], 1)) in nbset]
                    oth = [pp for pp in near if pp[7] != net]
                    wo = (org[0], org[1])
                    x = Wn.rasterize(own, oth, nb, keep, edges, wo, nu, tv)
                    lab = Wn.resample(path)
                    r = {"i": len(xs), "w": width, "tv": round(tv, 3), "layer": int(layer)}
                    r["D_pass"] = Wn.passes(path, width, oth, wo, nu)
                    rp = Wn.rule_path(width, oth, wo, nu, tv)
                    ev = float(np.clip(lab[-1][1], -Wn.V + 0.2, Wn.V - 0.2))
                    ep = Wn.rule_path(width, oth, wo, nu, ev)        # exit rule: aimed at the designer's own exit point
                    r["E_pass"] = Wn.passes(ep, width, oth, wo, nu); r["E_close"] = bool(Wn.close(ep, path))
                    if MODELS:
                        import torch
                        sys.path.insert(0, str(ROOT / "scripts"))
                        from e344_props import exit_mark
                        for key, t in (("Mr", "ribbon"), ("Me", "exit")):
                            xx = x if t == "ribbon" else exit_mark(x, ev)
                            with torch.no_grad():
                                pw = NETS[t](torch.from_numpy(xx.astype(np.float32))[None])[0].numpy()
                            r[key + "_pass"] = Wn.passes(pw, width, oth, wo, nu); r[key + "_close"] = bool(Wn.close(pw, path))
                    if ROWS_ONLY:
                        r["S_found"] = r["S_pass"] = r["S_close"] = False; xs.append(None); rows.append(r); continue
                    r["R_pass"] = Wn.passes(rp, width, oth, wo, nu); r["R_close"] = bool(Wn.close(rp, path))
                    # our search: cells blocked within CLR+0.03 of the true pad polygon (E343), 8 headings
                    obst = np.zeros((Wn.H, Wn.W), bool)
                    xy = Wn.cell_xy().reshape(-1, 2); wp = Wn.to_world(wo, nu, xy)
                    for pd in oth:
                        obst |= (Wn.pad_dist(pd, wp) < Wn.CLR + 0.03).reshape(Wn.H, Wn.W)
                    obst |= x[2] > 0
                    s_c = (int((0 + Wn.V) / Wn.G), int(Wn.U0 / Wn.G))
                    e_c = (int(np.clip((tv + Wn.V) / Wn.G, 0, Wn.H - 1)), Wn.W - 1)
                    try:
                        cp = LL.search(obst, width, s_c, e_c, 0.5)
                    except Exception:
                        cp = None
                    if cp is None:
                        r["S_found"] = False; r["S_pass"] = False; r["S_close"] = False
                    else:
                        sp_ = np.array([(-Wn.U0 + (c[1] + .5) * Wn.G, -Wn.V + (c[0] + .5) * Wn.G) for c in cp])
                        sp_[0] = (0, 0)
                        r["S_found"] = True; r["S_pass"] = Wn.passes(sp_, width, oth, wo, nu); r["S_close"] = bool(Wn.close(sp_, path))
                    xs.append(x.astype(np.float16)); ys.append(lab.astype(np.float32)); tvs.append(tv)
                    rows.append(r)
        if not xs:
            return n, {"windows": 0}
        if ROWS_ONLY:
            for r in rows:
                r["board"] = n
            return n, {"windows": len(xs), "rows": rows}
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f, x=np.stack(xs), y=np.stack(ys), tv=np.array(tvs, np.float32))
        for r in rows:
            r["board"] = n
        return n, {"windows": len(xs), "rows": rows}
    except Exception as e:
        return n, {"error": repr(e)[:200]}


def devv2():
    out = set()
    for f in (ROOT / "eval").rglob("*dev*v2*"):
        if f.is_file() and f.suffix in (".json", ".txt", ".jsonl"):
            try:
                out |= {w for w in __import__("re").findall(r"[A-Za-z0-9_.+-]+", f.read_text()) if (ROOT / "runs/fixtures" / w).exists()}
            except Exception:
                pass
    return out


def names():
    sp = json.load(open(ROOT / "runs/builder/e076/splits.json"))
    lay = {json.loads(l)["board"] for l in (ROOT / "runs/builder/e343/rows.jsonl").read_text().splitlines() if l.strip()}
    for f in (ROOT / "eval/baselines").glob("*dev-v2*"):
        pass
    return sp, lay


if __name__ == "__main__":
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    sp, lay = names()
    bad = set(sp["test"]) | set(sp.get("excluded_eval", [])) | lay | devv2()
    nm = [n for k in (("val",) if MODELS else ("train", "val")) for n in sp[k] if n not in bad
          and (ROOT / "runs/fixtures" / n / "raw.kicad_pcb").exists() and (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]
    if len(sys.argv) > 2:
        nm = nm[:int(sys.argv[2])]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 16) as ex:
        res = dict(ex.map(one, nm))
    err = {n: r["error"] for n, r in res.items() if "error" in r}
    with open(OUT / ("rows_model.jsonl" if MODELS else "rows_exit.jsonl" if ROWS_ONLY else "rows.jsonl"), "w") as fo:
        for n, r in res.items():
            for row in r.get("rows", []):
                fo.write(json.dumps(row) + "\n")
    summ = {"boards": len(nm), "with_windows": sum(1 for r in res.values() if r.get("windows")), "windows": sum(r.get("windows", 0) for r in res.values()),
            "errors": len(err), "first_err": list(err.items())[:2]}
    json.dump({"boards": {n: r.get("windows", 0) for n, r in res.items()}, "errors": err}, open(OUT / ("boards_model.json" if MODELS else "boards_exit.json" if ROWS_ONLY else "boards.json"), "w"))
    print(json.dumps(summ))
