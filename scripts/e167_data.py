"""E167 step 1: per training board -> rows of connections with a Router v40 label and pre-route features.
usage: e167_data.py pick N [lo hi]      -> print N train boards (e076 split 'train') with lo..hi connections
       e167_data.py run <board>         -> route (v40 as e143_launch 'off' arm, e13 budget via budget.for_input), autopsy, rows
       e167_data.py rows <board>        -> only autopsy + rows from an existing routed board (runs/builder/e167/work/<board>/)
Out: runs/builder/e167/work/<board>/{input,routed}.kicad_pcb, runs/builder/e167/rows/<board>.jsonl,
     runs/builder/e167/rows/<board>.sum.json (label counts, autopsy classes, partial score, vias ours/designer, seconds).
Labels: one_layer | via_done | open_via | open_wires | open_free | open_walled. Done rows = input-MST connections whose two
pads are joined in the routed copper (one_layer if joined by one layer's copper alone, no via); open rows = the autopsy's own
open list (counts equal autopsy.py's by construction). Features use only the unrouted board."""
import importlib.util, json, math, os, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
spec = importlib.util.spec_from_file_location("autopsy", root / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
DATA = Path.home() / "pcb-data/pcbench"
OUT = root / "runs/builder/e167"
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
LAB = {"free": "open_free", "via": "open_via", "wires": "open_wires", "walled": "open_walled"}


def train_boards():
    sp = json.load(open(root / "runs/builder/e076/splits.json"))
    return sorted(sp["train"])


def pick(n, lo=100, hi=400):
    out = []
    for name in train_boards():
        p = DATA / name / "unrouted.kicad_pcb"
        if not p.exists():
            continue
        try:
            c = len(A.ratsnest(A.parse_board(p)))
        except Exception:
            continue
        if lo <= c <= hi:
            out.append((name, c))
            if len(out) >= n:
                break
    print(json.dumps(out))


def run_router(name, cap=None):
    from eval import budget, metrics
    w = OUT / "work" / name
    w.mkdir(parents=True, exist_ok=True)
    src = DATA / name
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (src / ("unrouted" + ext)).exists():
            shutil.copyfile(src / ("unrouted" + ext), w / ("input" + ext))
    full = int(budget.for_input(w / "input.kicad_pcb")["route_s"])
    b = min(full, cap) if cap else full
    env = dict(os.environ, PCB_STAGES="0")
    t0 = time.time()
    with open(w / "log.json", "w") as lo, open(w / "err.log", "w") as er:
        r = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(w / "input.kicad_pcb"),
                            str(w / "routed.kicad_pcb"), str(b), "0"] + FLAGS, cwd=root, env=env, stdout=lo, stderr=er)
    return b, r.returncode, time.time() - t0, full


def restricted(b, net, pads):
    return {"layers": b["layers"], "nets": b["nets"], "pads": pads, "tracks": [t for t in b["tracks"] if t[6] == net],
            "arcs": [a for a in b["arcs"] if a[2] == net], "vias": [v for v in b["vias"] if v[4] == net],
            "zones": [z for z in b["zones"] if z[1] == net]}


def joined(b, net, pa, pb, layer=None):
    """pads pa, pb joined by the net's copper? layer: use only that layer's tracks, no vias."""
    r = restricted(b, net, [pa, pb])
    if layer is not None:
        r["tracks"] = [t for t in r["tracks"] if t[5] == layer]
        r["arcs"] = [a for a in r["arcs"] if a[0] == layer]
        r["zones"] = [z for z in r["zones"] if z[0] == layer]
        r["vias"] = []
    return not A.ratsnest(r)


def feats(bi, segs, edge_box):
    pads = bi["pads"]
    P = np.array([[p[0], p[1]] for p in pads]) if pads else np.zeros((0, 2))
    nl = len(bi["layers"])
    arr = np.array([s[:4] for s in segs]) if segs else np.zeros((0, 4))
    g = np.array([s[4] for s in segs])
    res = []
    for i, s in enumerate(segs):
        x1, y1, x2, y2 = s[:4]
        d1 = (x2 - x1) * (arr[:, 1] - y1) - (y2 - y1) * (arr[:, 0] - x1)
        d2 = (x2 - x1) * (arr[:, 3] - y1) - (y2 - y1) * (arr[:, 2] - x1)
        e1 = (arr[:, 2] - arr[:, 0]) * (y1 - arr[:, 1]) - (arr[:, 3] - arr[:, 1]) * (x1 - arr[:, 0])
        e2 = (arr[:, 2] - arr[:, 0]) * (y2 - arr[:, 1]) - (arr[:, 3] - arr[:, 1]) * (x2 - arr[:, 0])
        cross = int(((d1 * d2 < 0) & (e1 * e2 < 0) & (g != s[4])).sum())
        f = {"len": math.hypot(x2 - x1, y2 - y1), "cross": cross}
        for k, (x, y) in enumerate(((x1, y1), (x2, y2))):
            d = np.hypot(P[:, 0] - x, P[:, 1] - y)
            near = np.sort(d)
            f[f"dens{k}"] = int((d <= 2.0).sum()) - 1
            f[f"pitch{k}"] = float(near[1]) if len(near) > 1 else 0.0
            f[f"edge{k}"] = float(min(x - edge_box[0], edge_box[2] - x, y - edge_box[1], edge_box[3] - y))
            j = int(np.argmin(d))
            f[f"mask{k}"] = int(pads[j][6])
            f[f"tht{k}"] = int(bin(pads[j][6]).count("1") >= nl and nl > 1)
        res.append(f)
    return res


def make_rows(name, secs=None):
    w = OUT / "work" / name
    inp, rt = w / "input.kicad_pcb", w / "routed.kicad_pcb"
    t0 = time.time()
    bi, br = A.parse_board(inp), A.parse_board(rt)
    seg_in = A.ratsnest(bi, max_pads=5000)
    res = A.autopsy(rt, inp, None, None, crossings_budget=0)
    box = bi["bbox"]
    nl = len(bi["layers"])
    # pad lookup in the routed board by position and net
    pidx = {}
    for p in br["pads"]:
        if p[7]:
            pidx.setdefault((p[7], round(p[0], 2), round(p[1], 2)), p)

    def pad(net, x, y):
        return pidx.get((net, round(x, 2), round(y, 2)))
    nconn = len(seg_in)
    fe = feats(bi, seg_in, box)
    rows = []
    rid = {n: i for i, n in enumerate(br["nets"])}   # net ids differ between the input and the routed file: go by name
    for s, f in zip(seg_in, fe):
        rn = rid.get(bi["nets"][s[4]])
        pa, pb = (pad(rn, s[0], s[1]), pad(rn, s[2], s[3])) if rn else (None, None)
        if not pa or not pb or not joined(br, rn, pa, pb):
            continue   # open ones come from the autopsy list below
        one = any(joined(br, rn, pa, pb, l) for l in range(nl))
        rows.append(dict(f, board=name, net=bi["nets"][s[4]], a=s[:2], b=s[2:4], label="one_layer" if one else "via_done"))
    ops = res["list"]
    ofe = feats(bi, [[o["a"][0], o["a"][1], o["b"][0], o["b"][1], hash(o["net"]) & 0xffff] for o in ops], box) if ops else []
    for o, f in zip(ops, ofe):
        rows.append(dict(f, board=name, net=o["net"], a=o["a"], b=o["b"], label=LAB[o["class"]], blockers=o["blockers"]))
    for r in rows:
        r.update(layers=nl, board_conns=nconn)
    (OUT / "rows").mkdir(parents=True, exist_ok=True)
    with open(OUT / "rows" / f"{name}.jsonl", "w") as fo:
        for r in rows:
            fo.write(json.dumps(r) + "\n")
    cnt = {}
    for r in rows:
        cnt[r["label"]] = cnt.get(r["label"], 0) + 1
    summ = {"board": name, "connections": nconn, "label_counts": cnt, "autopsy_classes": res["classes"], "opens": res["opens"],
            "partial": res.get("live"), "vias": res["vias"], "layers": nl, "rows_s": round(time.time() - t0, 1)}
    summ.update(secs or {})
    summ["match"] = all(cnt.get(LAB[c], 0) == n for c, n in res["classes"].items())
    (OUT / "rows" / f"{name}.sum.json").write_text(json.dumps(summ))
    return summ


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "pick":
        pick(int(sys.argv[2]), *(int(x) for x in sys.argv[3:5]))
    elif cmd == "run":
        cap = int(sys.argv[3]) if len(sys.argv) > 3 else None
        b, rc, s, full = run_router(sys.argv[2], cap)
        print(json.dumps(make_rows(sys.argv[2], {"budget_s": full, "cap_s": cap, "used_budget_s": b, "exit": rc, "route_s": round(s)})))
    elif cmd == "rows":
        print(json.dumps(make_rows(sys.argv[2])))
