"""E371 step 1: per-group table from the 8 plan variants of the E369 plain run (BO8 work dirs).
Row = board x variant x group: starting-board features, the variant's choice (trunk yes/no, order rank), label = kept side-by-side mm
of the bundles of that group in the variant's own lay (same measure as own_sbs, split by group). Writes runs/builder/e371/table.jsonl."""
import json, sys, importlib.util
from pathlib import Path
from multiprocessing import Pool
ROOT = Path(__file__).resolve().parents[2]
W = ROOT / "runs/builder/e369/plain/work"
OUT = ROOT / "runs/builder/e371"


def ap():
    sp = importlib.util.spec_from_file_location("autopsy_e371", ROOT / "tools/autopsy.py")
    A = importlib.util.module_from_spec(sp); sys.modules["autopsy_e371"] = A; sp.loader.exec_module(A)
    return A


def ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])


def cross(s, t):
    a, b, c, d = (s[0], s[1]), (s[2], s[3]), (t[0], t[1]), (t[2], t[3])
    return ccw(a, c, d) != ccw(b, c, d) and ccw(a, b, c) != ccw(a, b, d)


def board(b):
    try:
        A = ap(); wd = W / b / "BO8"; src = str(wd / "input.kicad_pcb")
        bi = A.parse_board(Path(src)); seg = A.ratsnest(bi, max_pads=5000); bds = A.find_bundles(bi, src, seg)
        js = [json.loads((wd / f"lay.kicad_pcb.v{k}.json").read_text()) for k in range(8)]
        uni = {}
        for j in js:
            for g in j["groups"]:
                if "wires" in g:
                    uni.setdefault(frozenset(g["uw_nets"]), g)
        ids = list(uni)
        rows = []
        for k in range(8):
            by = A._segs_by_net(A.parse_board(wd / f"lay.kicad_pcb.v{k}"))
            lab = {}
            for bd in bds:
                n = bd["nets"]; pp = min(bd["pitch_a"], bd["pitch_b"])
                m = sum(A._side_by_side(by.get(n[i]), by.get(n[i + 1]), pitch=pp) for i in range(len(n) - 1))
                for gi, key in enumerate(ids):
                    if n[0] in key:
                        lab[gi] = lab.get(gi, 0.0) + m; break
            pos = {}
            for p, g in enumerate(js[k]["groups"]):
                if "wires" in g:
                    pos[frozenset(g["uw_nets"])] = p
            n_tr = len(pos)
            for gi, key in enumerate(ids):
                g = uni[key]; e = g["ends"]
                ncr = sum(1 for o in ids if o is not key and cross(e, uni[o]["ends"]))
                ncr_tr = sum(1 for o in ids if o is not key and o in pos and cross(e, uni[o]["ends"]))
                ncr_ear = sum(1 for o in ids if o is not key and o in pos and key in pos and pos[o] < pos[key] and cross(e, uni[o]["ends"]))
                rows.append(dict(board=b, var=k, g=gi, wires=g["wires"], width=g["width_mm"], run=g["run_mm"], parts=len(g["parts"]),
                                 dist=((e[2] - e[0]) ** 2 + (e[3] - e[1]) ** 2) ** .5, ncross=ncr, ncross_tr=ncr_tr, ncross_earlier=ncr_ear,
                                 ngroups=len(ids), frac_tr=n_tr / len(ids), trunk=int(key in pos), rank=(pos[key] / len(ids)) if key in pos else -1.0,
                                 kept=round(lab.get(gi, 0.0), 2)))
        return rows
    except Exception as ex:
        return [dict(board=b, err=str(ex)[:120])]


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(ROOT / "runs/builder/e369/plain/rows34.jsonl")]
    done = sorted({r["board"] for r in rows if r["arm"] == "BO8" and r.get("own_sbs") and all(x is not None for x in r["own_sbs"])})
    done = [b for b in done if all((W / b / "BO8" / f"lay.kicad_pcb.v{k}.json").exists() for k in range(8))]
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool(4) as p, open(OUT / "table.jsonl", "w") as f:
        for rs in p.imap_unordered(board, done):
            for r in rs:
                f.write(json.dumps(r) + "\n")
    print(len(done), "boards")
