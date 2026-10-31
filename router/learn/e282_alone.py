"""E282 step 1 (informational): finisher SEQUENCE vs ALONE on one board.
usage: python3 scripts/e282_alone.py <board-name-substring>
Input board = Router v40 routed board of fr-keepout@v40-e14-c1 (same router commit; the finisher run overwrote its own input).
Writes runs/builder/e282/<board>.json."""
import json, math, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import router.finish.own_finisher as of
import router.learn.viaspot.maze_finisher as MF
from router.fr_keepout import last_pass

src_root = ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2"
name = next(p.name for p in src_root.iterdir() if sys.argv[1] in p.name)
s = src_root / name / "s0"
routed, inp = s / "routed.kicad_pcb", s / "input.kicad_pcb"
out = ROOT / "runs/builder/e282" / name
out.mkdir(parents=True, exist_ok=True)
before0, _, bt0 = last_pass._score(routed, inp)
opens = sorted(of._opens(routed, inp), key=lambda o: o["length"])
key = of._key
res = {"board": name, "opens_in": before0[1], "n_opens": len(opens)}
BIG = time.time() + 6 * 3600

# (a) SEQUENCE: same as the Referee run (round 1, shortest first)
t0 = time.time()
cand, kept, found = of._batch(routed, inp, opens, out / "seq", bt0, before0, time.time() + 600)
seq = {key(o) for o in kept}
res["seq"] = {"laid": found, "closed": len(kept), "s": round(time.time() - t0)}
# untried at cap: the Referee budget share was 0.5 of the budget; round 1 took 10-16 s, so none hit the cap
res["untried_at_cap"] = 0

# (b) ALONE
F = MF.Finisher(routed, inp)
clr = F.rules["clearance"]
alone = {}
paths = {}
for i, o in enumerate(opens):
    t1 = time.time()
    try:
        _, k, _ = of._batch(routed, inp, [o], out / "alone", bt0, before0, BIG)
    except Exception as e:  # noqa: BLE001
        k = []
    closed = bool(k)
    alone[key(o)] = closed
    if closed:
        try:
            r = F.lay(o, None)
        except Exception:  # noqa: BLE001
            r = None
        if r:
            paths[key(o)] = (o["net"], r)
    print(name, i, closed, round(time.time() - t1, 1), flush=True)


def sd(a, b):
    ax, ay, bx, by = a; cx, cy, dx, dy = b
    def pt(px, py, x1, y1, x2, y2):
        vx, vy = x2 - x1, y2 - y1
        L = vx * vx + vy * vy
        t = 0 if L == 0 else max(0, min(1, ((px - x1) * vx + (py - y1) * vy) / L))
        return math.hypot(px - x1 - t * vx, py - y1 - t * vy)
    def cross(p1, p2, p3, p4):
        def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return o(p1, p2, p3) * o(p1, p2, p4) < 0 and o(p3, p4, p1) * o(p3, p4, p2) < 0
    if cross((ax, ay), (bx, by), (cx, cy), (dx, dy)):
        return 0.0
    return min(pt(ax, ay, cx, cy, dx, dy), pt(bx, by, cx, cy, dx, dy), pt(cx, cy, ax, ay, bx, by), pt(dx, dy, ax, ay, bx, by))


cnt = {}
ks = list(paths)
for k1 in ks:
    n1, r1 = paths[k1]
    c = 0
    for k2 in ks:
        if k2 == k1:
            continue
        n2, r2 = paths[k2]
        if n1 == n2:
            continue
        lim = r1["w"] / 2 + r2["w"] / 2 + clr
        hit = any(a[0] == b[0] and sd(a[1:], b[1:]) < lim for a in r1["segs"] for b in r2["segs"])
        c += hit
    cnt[k1] = c
ac = [k for k, v in alone.items() if v]
res["alone_closed"] = len(ac)
res["alone_not_seq"] = len([k for k in ac if k not in seq])
res["mean_cross"] = round(sum(cnt.values()) / max(1, len(cnt)), 2)
lab = {k: (k[0], k[1], k[2]) for k in cnt}
res["top10"] = [{"net": k[0], "a": k[1], "b": k[2], "cross": v, "seq": k in seq}
                for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])[:10]]
(out.parent / (name + ".json")).write_text(json.dumps(res, indent=1))
print(json.dumps({k: v for k, v in res.items() if k != "top10"}))
