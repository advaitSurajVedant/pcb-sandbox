"""E259 (measure only): per 'wires' open of a saved own-finisher board, lift ALL blocker nets' copper within WIN mm of the
open's straight line, lay the open with the finisher search, re-lay every lifted net's new opens, DRC the result.
Run: uv run python scripts/e259_lift.py <board-name-substring> [--drc] > one board per call; writes runs/builder/e259/<board>.json"""
from __future__ import annotations

import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from router.learn.viaspot import maze_finisher as M  # noqa: E402

AUT = ROOT / "runs/autopsy/own-finisher@v1-e14-c1/dev-v2-rs2"
WIN = 10.0
BLK = re.compile(r"\t\((segment|via)\n(?:\t\t.*\n)*?\t\)\n")


def dseg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def lift(txt, ids, nets, a, b):
    want = {ids[n] for n in nets if n in ids}
    out, n_lift, per = [], 0, {}
    pos = 0
    for m in BLK.finditer(txt):
        blk = m.group(0)
        mn = re.search(r"\(net (\d+)\)", blk)
        if not mn or int(mn.group(1)) not in want:
            continue
        pts = [tuple(map(float, g)) for g in re.findall(r"\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)", blk)]
        if any(dseg(x, y, a[0], a[1], b[0], b[1]) <= WIN for x, y in pts):
            out.append(txt[pos:m.start()])
            pos = m.end()
            n_lift += 1
            per[mn.group(1)] = per.get(mn.group(1), 0) + 1
    out.append(txt[pos:])
    return "".join(out), n_lift, per


def main():
    key = sys.argv[1]
    do_drc = "--drc" in sys.argv
    f = next(p for p in sorted(AUT.glob("*.json")) if key in p.name and p.name != "summary.json")
    d = json.load(open(f))
    routed, inp = ROOT / d["routed"], ROOT / d["input"]
    outd = ROOT / "runs/builder/e259"
    outd.mkdir(parents=True, exist_ok=True)
    opens = [o for o in d["list"] if o["class"] == "wires"]
    txt = routed.read_text()
    ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', txt, re.M)}
    rows = []
    for k, o in enumerate(opens):
        t0 = time.time()
        row = {"net": o["net"], "blockers": len(o["blockers"]), "lifted_items": 0, "target_laid": False,
               "relaid": 0, "lifted_opens": 0, "drc_new": None, "status": ""}
        try:
            ltxt, n, per = lift(txt, ids, o["blockers"], o["a"], o["b"])
            row["lifted_items"], row["lifted_nets_hit"] = n, len(per)
            lp = outd / ("lift_%s_%d.kicad_pcb" % (f.stem[-12:], k))
            lp.write_text(ltxt)
            for ext in (".kicad_pro", ".kicad_dru"):
                if routed.with_suffix(ext).exists():
                    lp.with_suffix(ext).write_bytes(routed.with_suffix(ext).read_bytes())
            F = M.Finisher(lp, inp)
            nets = set(o["blockers"]) | {o["net"]}
            res = F.A.autopsy(str(lp), str(inp), crossings_budget=0)
            todo = [x for x in res["list"] if x["net"] in nets]
            same = lambda x: x["net"] == o["net"] and (abs(x["a"][0] - o["a"][0]) < 0.01 or abs(x["a"][0] - o["b"][0]) < 0.01)
            tgt = [x for x in todo if same(x)]
            rest = sorted([x for x in todo if not same(x)], key=lambda x: x["length"])
            row["lifted_opens"] = len(rest)
            laid, chunks = 0, []
            ok_t = False
            for i, x in enumerate(tgt + rest):
                r = F.lay(x)
                if not r:
                    if x in tgt:
                        break
                    continue
                F.paint(F.idx[x["net"]], r["w"], r["segs"], r["vias"])
                chunks.append(M.lines_for(F, ids, x["net"], r)[0])
                if x in tgt:
                    ok_t = True
                else:
                    laid += 1
            row["target_laid"], row["relaid"] = ok_t, laid
            row["status"] = ("not laid" if not ok_t else "laid, all re-laid" if laid == len(rest) else "laid, lifted net lost")
            if do_drc and ok_t and laid == len(rest):
                cand = outd / "cand.kicad_pcb"
                M.write(lp, cand, chunks)
                from router.fr_keepout import last_pass
                b0, _, bt0 = last_pass._score(routed, inp)
                b1, _, bt1 = last_pass._score(cand, inp)
                row["drc_new"] = sum(max(0, v - bt0.get(t, 0)) for t, v in bt1.items())
                row["opens_before_after"] = [b0[1], b1[1]]
            lp.unlink()
        except Exception as e:  # noqa: BLE001
            row["status"] = "err %s %s" % (type(e).__name__, str(e)[:80])
        row["s"] = round(time.time() - t0)
        rows.append(row)
        print(json.dumps(row), flush=True)
    (outd / (f.stem.split("__", 1)[-1] + ".json")).write_text(json.dumps(rows, indent=1))


main()
