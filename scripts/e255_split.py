"""E255: once-counted bundle score and split of the lost side-by-side length into L/A/O. Informational.
L = pair is routed, but its wires run parallel close together on OTHER layers (cap: that length);
A = routed, rest of the lost length (same layer but apart / different paths); O = either net still open on ours.
Each net belongs to one bundle (the one with most wires); a pair counts if both nets belong to it."""
import importlib.util, json, math, sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e256_lib  # noqa: E402
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = ap
spec.loader.exec_module(ap)
RUN = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"


def other_layer_sbs(s1, s2, pitch, clearance=0.15, step=0.25):
    """like autopsy._side_by_side but counts only neighbours on a different layer."""
    if not s1 or not s2:
        return 0.0
    tot = 0.0
    for s in s1:
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        if L < 1e-6:
            continue
        ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
        dmax = max(0.6, 2.5 * (s[4] + clearance), 1.2 * pitch)
        n = max(1, int(L / step))
        oth = [o for o in s2 if o[5] != s[5]]
        for k in range(n):
            px, py = s[0] + ux * (k + 0.5) * L / n, s[1] + uy * (k + 0.5) * L / n
            for o in oth:
                Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                    continue
                if ap._pt_seg(px, py, o) <= dmax:
                    tot += L / n
                    break
    return tot


def run(name, rt_override=None, ignore_open=False):
    d = RUN / name / "s0"
    inp, rt = d / "input.kicad_pcb", d / "routed.kicad_pcb"
    if rt_override:
        rt = Path(rt_override)
    des = ap._designer(ROOT, name)
    if not (inp.exists() and rt.exists() and des):
        return {"board": name, "skip": "missing files"}
    try:
        bi = ap.parse_board(inp)
        seg_in = ap.ratsnest(bi, max_pads=5000)
        bundles = ap.find_bundles(bi, str(inp), seg_in)
        if not bundles:
            return {"board": name, "skip": "no bundles"}
        b, dd = ap.parse_board(rt), ap.parse_board(e256_lib.norm_path(des))
        open_nets = set() if ignore_open else {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
        ob, db = ap._segs_by_net(b), ap._segs_by_net(dd)
        owner = {}
        for i, bd in enumerate(bundles):  # sorted by wires desc: first wins
            for n in bd["nets"]:
                owner.setdefault(n, i)
        rows = []
        for i, bd in enumerate(bundles):
            nets, pp = bd["nets"], min(bd["pitch_a"], bd["pitch_b"])
            D = O = L = A = Oo = 0.0
            for n1, n2 in zip(nets, nets[1:]):
                if owner[n1] != i or owner[n2] != i:
                    continue
                dm = ap._side_by_side(db.get(n1), db.get(n2), pitch=pp)
                om = ap._side_by_side(ob.get(n1), ob.get(n2), pitch=pp)
                lost = max(0.0, dm - om)
                D += dm
                O += min(om, dm)
                if n1 in open_nets or n2 in open_nets:
                    Oo += lost
                else:
                    l = min(lost, other_layer_sbs(ob.get(n1), ob.get(n2), pp))
                    L += l
                    A += lost - l
            rows.append({"a": bd["a"], "b": bd["b"], "wires": bd["wires"], "D": D, "K": O, "L": L, "A": A, "O": Oo})
        return {"board": name, "rows": rows}
    except Exception as e:  # noqa: BLE001
        return {"board": name, "skip": "error " + str(e)[:100]}


if __name__ == "__main__":
    names = sorted(p.name for p in RUN.iterdir() if (p / "s0").is_dir())
    with Pool(8) as p:
        res = p.map(run, names, chunksize=1)
    out = ROOT / "runs/builder/e256/e255fixed"
    out.mkdir(parents=True, exist_ok=True)
    (out / "raw.json").write_text(json.dumps(res))
    lines = ["# E255 table (informational; v40 e14-c2, each net in one bundle)", "",
             "| board | designer mm | kept mm | L | A | O |", "|---|---|---|---|---|---|"]
    T = dict(D=0, K=0, L=0, A=0, O=0)
    allb, skipped = [], []
    for r in res:
        if "skip" in r:
            skipped.append(f"{r['board']}: {r['skip']}")
            continue
        s = {k: sum(x[k] for x in r["rows"]) for k in T}
        for k in T:
            T[k] += s[k]
        lines.append(f"| {r['board'][:40]} | {s['D']:.0f} | {s['K']:.0f} | {s['L']:.0f} | {s['A']:.0f} | {s['O']:.0f} |")
        allb += [(x["D"] - x["K"], r["board"], x) for x in r["rows"]]
    lines += ["", f"TOTAL designer {T['D']:.0f} kept {T['K']:.0f} score {T['K']/max(T['D'],1):.3f} L {T['L']:.0f} A {T['A']:.0f} O {T['O']:.0f}",
              "", "## top 15 bundles by loss", "| board | parts | wires | designer | kept | L | A | O |", "|---|---|---|---|---|---|---|---|"]
    for loss, bn, x in sorted(allb, key=lambda t: -t[0])[:15]:
        lines.append(f"| {bn[:30]} | {x['a']}-{x['b']} | {x['wires']} | {x['D']:.0f} | {x['K']:.0f} | {x['L']:.0f} | {x['A']:.0f} | {x['O']:.0f} |")
    lines += ["", "skipped: " + "; ".join(skipped)]
    (out / "table.md").write_text("\n".join(lines))
    lost = T["L"] + T["A"] + T["O"]
    print(json.dumps({"score": round(T["K"] / max(T["D"], 1), 3), "lost": round(lost), "L": round(T["L"] / max(lost, 1), 2),
                      "A": round(T["A"] / max(lost, 1), 2), "O": round(T["O"] / max(lost, 1), 2), "skipped": len(skipped)}))
