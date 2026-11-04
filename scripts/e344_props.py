"""E344 step 5: fan-out proposals for the lay-alone arms, per board, in board coordinates (mm).
usage: /usr/bin/python3 scripts/e344_props.py --arms rule,exitrule[,mribbon,mexit] [--boards a,b] [--procs 8]
Out: runs/builder/e344/props/<arm>/<board>.json = {"<x>,<y>": [[x, y], ...]}  key = pad position rounded to 0.01 mm; the path
starts at the pad and ends at the window edge (3 mm out). Models (mribbon / mexit) read runs/builder/e344/job/<target>.pt
and run on CPU here. Rule arms need no model. exitrule / mexit use the designer's own exit point (v of the designer path at the
window edge); a window with no designer path gets no exit proposal (the lay searches that end as before)."""
import sys, json, math, argparse
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "runs/builder/e344/props"
import e344_build as B
from router.learn import e344_windows as Wn


def models(arms):
    import torch
    from router.learn import e344_fanout as F
    nets = {}
    for a, t in (("mribbon", "ribbon"), ("mexit", "exit")):
        if a in arms:
            ck = torch.load(ROOT / "runs/builder/e344/job" / (t + ".pt"), map_location="cpu")
            net = F.Net(); net.load_state_dict(ck["state"]); net.eval(); nets[a] = net
    return nets


def exit_mark(x, ev):
    x = x.copy(); x[5] = 0
    r = int(np.clip((ev + Wn.V) / Wn.G, 0, Wn.H - 1))
    x[5, max(r - 1, 0):r + 2, Wn.W - 2:Wn.W] = 1.0
    return x


def one(args):
    n, arms = args
    out = {a: {} for a in arms}
    try:
        A = B.load_ap()
        inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
        bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        raw = A.parse_board(ROOT / "runs/fixtures" / n / "raw.kicad_pcb")
        by = {}
        for s in raw["tracks"]:
            by.setdefault(raw["nets"][s[6]], []).append([s[0], s[1], s[2], s[3], s[4], s[5]])
        pads = bi["pads"]
        keep = [(v[0], v[1], v[2] / 2 + 0.2) for v in bi["vias"] if v[4]]
        edges = bi["edges"]
        nets = models(arms) if any(a.startswith("m") for a in arms) else {}
        P = np.array([[p[0], p[1]] for p in pads]) if pads else np.zeros((0, 2))
        ends_all = [tuple(e) for b in found for e in b["ends_a"] + b["ends_b"]]
        nbset = {(round(e[0], 1), round(e[1], 1)) for e in ends_all}
        seen = set()
        for b in found:
            for side, other in (("ends_a", "ends_b"), ("ends_b", "ends_a")):
                E = np.array(b[side], float); O = np.array(b[other], float)
                if len(E) < 3:
                    continue
                ctr = E.mean(0)
                axis = np.linalg.svd(E - ctr, full_matrices=False)[2][0]
                nrm = np.array([-axis[1], axis[0]])
                if (O.mean(0) - ctr) @ nrm < 0:
                    nrm = -nrm
                nu = (float(nrm[0]), float(nrm[1]))
                nv = np.array([-nu[1], nu[0]])
                lat = (E - ctr) @ nv
                sp = np.diff(np.sort(lat)); p_this = float(np.median(sp)) if len(sp) else 0.0
                sp_o = np.diff(np.sort((O - O.mean(0)) @ nv)); p_o = float(np.median(np.abs(sp_o))) if len(sp_o) else p_this
                p_lane = min(p for p in (p_this, p_o) if p > 0.05) if max(p_this, p_o) > 0.05 else p_this
                for k in range(len(E)):
                    org = (float(E[k][0]), float(E[k][1]))
                    key = "%.2f,%.2f" % org
                    if key in seen:
                        continue
                    seen.add(key)
                    d = np.hypot(P[:, 0] - org[0], P[:, 1] - org[1]) if len(P) else np.array([9.0])
                    j = int(d.argmin())
                    if d[j] > 0.3:
                        continue
                    net = pads[j][7]
                    if not net or A._is_power(bi["nets"][net]):
                        continue
                    lm = pads[j][6]
                    lay_ok = {i for i in range(len(bi["layers"])) if lm >> i & 1}
                    dp = B.designer_path(by.get(bi["nets"][net], []), (pads[j][0], pads[j][1]), nu, lay_ok)
                    tv = float(lat[k] * (p_lane / p_this - 1.0)) if p_this > 0.05 else 0.0
                    tv = float(np.clip(tv, -Wn.V + 0.2, Wn.V - 0.2))
                    width = dp[2] if dp else 0.2
                    layer = dp[1] if dp else 0
                    near = [pp for pp in pads if math.hypot(pp[0] - org[0], pp[1] - org[1]) < 5 + max(pp[2], pp[3]) and pp[6] >> layer & 1]
                    own = [pp for pp in near if pp[7] == net]
                    nb = [pp for pp in near if pp[7] != net and (round(pp[0], 1), round(pp[1], 1)) in nbset]
                    oth = [pp for pp in near if pp[7] != net]
                    x = Wn.rasterize(own, oth, nb, keep, edges, org, nu, tv)
                    ev = None
                    lab = None
                    if dp is not None:
                        lab = Wn.resample(dp[0])
                        if dp[0][:, 0].max() >= 2.5:
                            ev = float(np.clip(lab[-1][1], -Wn.V + 0.2, Wn.V - 0.2))
                    for a in arms:
                        if a == "designer":
                            if lab is None:
                                continue
                            pw = lab
                        elif a == "rule":
                            pw = Wn.rule_path(width, oth, org, nu, tv)
                        elif a == "exitrule" and ev is not None:
                            pw = Wn.rule_path(width, oth, org, nu, ev)
                        elif a in nets:
                            xx = x if a == "mribbon" else (exit_mark(x, ev) if ev is not None else None)
                            if xx is None:
                                continue
                            import torch
                            with torch.no_grad():
                                pw = nets[a](torch.from_numpy(xx.astype(np.float32))[None])[0].numpy()
                        else:
                            continue
                        w = Wn.to_world(org, nu, pw)
                        out[a][key] = [[round(float(q[0]), 3), round(float(q[1]), 3)] for q in w]
    except Exception as e:
        return n, {"error": repr(e)[:200]}
    return n, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="rule,exitrule")
    ap.add_argument("--boards", default="")
    ap.add_argument("--procs", type=int, default=8)
    a = ap.parse_args()
    arms = a.arms.split(",")
    if a.boards:
        nm = a.boards.split(",")
    else:
        nm = sorted({json.loads(l)["board"] for l in open(ROOT / "runs/builder/e343/rows.jsonl") if l.strip()})
    for r in arms:
        (OUT / r).mkdir(parents=True, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    cnt, err = {r: 0 for r in arms}, {}
    with ProcessPoolExecutor(a.procs) as ex:
        for n, o in ex.map(one, [(n, arms) for n in nm]):
            if "error" in o:
                err[n] = o["error"]; continue
            for r in arms:
                json.dump(o[r], open(OUT / r / (n + ".json"), "w"))
                cnt[r] += len(o[r])
    print(json.dumps({"boards": len(nm), "props": cnt, "errors": len(err), "first_err": list(err.items())[:2]}))


if __name__ == "__main__":
    main()
