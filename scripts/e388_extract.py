"""E388 step 1a: cut boards into 10 mm windows; pad/ratsnest features (input only) + designer labels (vias, sbs mm).
uv run python scripts/e388_extract.py [maxtrain]  -> runs/builder/e388/rows.jsonl"""
import json, math, sys, signal
from pathlib import Path
from multiprocessing import Pool
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import section_score as S
A = S.A
OUT = ROOT / "runs" / "builder" / "e388"


class TO(Exception):
    pass


def _alarm(*a):
    raise TO("timeout")


def one(args):
    name, split, inp, des, wins = args
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(600)
    try:
        bi, d = A.parse_board(inp), A.parse_board(des)
        seg_in = A.ratsnest(bi, max_pads=5000)
        found = A.find_bundles(bi, str(inp), seg_in)
        bundles, pinends = [], []
        for bd in found:
            pts = bd["ends_a"] + bd["ends_b"]
            pinends += pts
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            bundles.append({"nets": bd["nets"], "pp": min(bd["pitch_a"], bd["pitch_b"]),
                            "bbox": [min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1]})
        side = S.Side.__new__(S.Side)
        side.b = d
        side.names = d["nets"]
        side.segs = np.array([[t[0], t[1], t[2], t[3], t[4], t[5], t[6]] for t in d["tracks"]]) if d["tracks"] else np.zeros((0, 7))
        side.vias = np.array([[v[0], v[1]] for v in d["vias"]]) if d["vias"] else np.zeros((0, 2))
        side.gaps = np.zeros((0, 3))
        side.clear = 0.15
        side.pinends = pinends
        if wins is None:
            wins = S.tile(list(bi["bbox"]), 10.0, 5.0)
        P = np.array([[p[0], p[1], p[6]] for p in bi["pads"]]) if bi["pads"] else np.zeros((0, 3))
        mask_at = {(round(p[0], 2), round(p[1], 2)): int(p[6]) for p in bi["pads"]}
        nl = len(bi["layers"])
        # per ratsnest line: do its two pads sit on different copper sides (no common layer)?
        difl = []
        for s in seg_in:
            ma = mask_at.get((round(s[0], 2), round(s[1], 2)), 1)
            mb = mask_at.get((round(s[2], 2), round(s[3], 2)), 1)
            difl.append((ma & mb) == 0)
        rows = []
        for w in wins:
            x0, y0, x1, y1 = w
            dd = side.window(w, bundles)
            m = (P[:, 0] >= x0) & (P[:, 0] <= x1) & (P[:, 1] >= y0) & (P[:, 1] <= y1) if len(P) else np.zeros(0, bool)
            npad = int(m.sum())
            th = int(sum(1 for q in P[m] if bin(int(q[2])).count("1") > 1)) if npad else 0
            cross = through = enter = diffl = 0
            rlen = 0.0
            for s, df in zip(seg_in, difl):
                c = S.clip((s[0], s[1], s[2], s[3], 0, 0), x0, y0, x1, y1)
                if c is None:
                    continue
                cross += 1
                a_in = x0 <= s[0] <= x1 and y0 <= s[1] <= y1
                b_in = x0 <= s[2] <= x1 and y0 <= s[3] <= y1
                if not (a_in or b_in):
                    through += 1
                elif a_in != b_in:
                    enter += 1
                diffl += int(df)
                rlen += math.hypot(c[2] - c[0], c[3] - c[1])
            rows.append({"board": name, "split": split, "win": [round(v, 1) for v in w], "layers": nl,
                         "pads": npad, "th": th,
                         "pin_row": sum(1 for q in pinends if x0 <= q[0] <= x1 and y0 <= q[1] <= y1),
                         "cross": cross, "through": through, "enter": enter, "difl": diffl, "rlen": round(rlen, 1),
                         "bundles": sum(1 for b in bundles if not (b["bbox"][2] < x0 or b["bbox"][0] > x1 or b["bbox"][3] < y0 or b["bbox"][1] > y1)),
                         "d_vias": dd["vias"], "d_sbs": dd["sbs_mm"], "d_wire": dd["wire_mm"]})
        signal.alarm(0)
        return name, rows, None
    except BaseException as e:
        return name, [], repr(e)[:200]


if __name__ == "__main__":
    mx = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9
    dev = json.load(open(ROOT / "data/manifests/dev-v2.json"))["ids"]
    wj = {}
    for l in open(ROOT / "runs/builder/e386/windows.jsonl"):
        r = json.loads(l)
        if r["kind"] == "tile":
            wj.setdefault(r["board"], []).append(tuple(r["win"]))
    jobs = []
    for n in dev:
        inp = ROOT / "data/boards" / n / "input.kicad_pcb"
        des = ROOT / "runs/fixtures" / n[len("pcbench__"):] / "raw.kicad_pcb"
        if inp.exists() and des.exists() and n in wj:
            jobs.append((n, "dev", inp, des, wj[n]))
    ds = set(dev)
    tr = [n for n in sorted(p.name for p in (ROOT / "data/boards").iterdir()) if n not in ds]
    if len(tr) > mx:
        tr = [str(x) for x in np.random.RandomState(0).permutation(tr)[:mx]]
    for n in tr:
        d = ROOT / "data/boards" / n
        if (d / "input.kicad_pcb").exists() and (d / "reference.kicad_pcb").exists():
            jobs.append((n, "train", d / "input.kicad_pcb", d / "reference.kicad_pcb", None))
    nerr = 0
    with Pool(8) as p, open(OUT / "rows.jsonl", "w") as f:
        for name, rows, err in p.imap_unordered(one, jobs):
            if err:
                nerr += 1
                print("ERR", name, err[:80])
            for r in rows:
                f.write(json.dumps(r) + "\n")
    print("boards", len(jobs), "errors", nerr)
