"""E273 d1: split spreading mm of neighbouring bus wires into (a) obstacle between, (b) unequal pitch, (c) near limit, (d) other. Informational."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as S, e268_parts as P
ap, ROOT = S.ap, S.ROOT
import e256_lib


def samples(bundles, g, ob, open_nets, nid):
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    out = []
    for i, bd in enumerate(bundles):
        pp = min(bd["pitch_a"], bd["pitch_b"])
        ratio = max(bd["pitch_a"], bd["pitch_b"]) / max(pp, 1e-6)
        nets = bd["nets"]
        for n1, n2 in zip(nets, nets[1:]):
            if owner[n1] != i or owner[n2] != i or n1 in open_nets or n2 in open_nets:
                continue
            s2 = ob.get(n2) or []
            ok = {nid.get(n1, -9), nid.get(n2, -9), 0}
            for s in ob.get(n1) or []:
                L = math.hypot(s[2] - s[0], s[3] - s[1])
                if L < 1e-6:
                    continue
                ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
                lim = max(0.6, 2.5 * (s[4] + 0.15), 1.2 * pp)
                n = max(1, int(L / 0.25)); w = L / n
                for k in range(n):
                    px, py = s[0] + ux * (k + .5) * w, s[1] + uy * (k + .5) * w
                    best = None
                    for o in s2:
                        if o[5] != s[5]:
                            continue
                        Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                        if Lo < 1e-6 or abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                            continue
                        dx, dy = o[2] - o[0], o[3] - o[1]
                        t = max(0, min(1, ((px - o[0]) * dx + (py - o[1]) * dy) / (dx * dx + dy * dy)))
                        q = (o[0] + t * dx, o[1] + t * dy)
                        d = math.hypot(px - q[0], py - q[1])
                        if best is None or d < best[0]:
                            best = (d, q)
                    if best is None:
                        continue
                    d, q = best
                    if d <= lim:
                        out.append(dict(kind="kept", w=w, pt=(px, py), q=q, ok=ok, layer=s[5], pp=pp))
                        continue
                    m = max(2, int(d / 0.2)); obst = False
                    for j in range(1, m):
                        x = q[0] + (px - q[0]) * j / m; y = q[1] + (py - q[1]) * j / m
                        if not S.clear_at(g, x, y, s[5], ok, 0.05):
                            obst = True; break
                    c = "a" if obst else "b" if ratio >= 1.5 else "c" if d < 2 * lim else "d"
                    out.append(dict(kind="spread", w=w, cls=c))
    return out


def one_side(g, smp):
    pt, q = smp["pt"], smp["q"]
    d = math.hypot(pt[0] - q[0], pt[1] - q[1]) or 1e-6
    ex, ey = (pt[0] - q[0]) / d, (pt[1] - q[1]) / d
    sides = 0
    for sg, (cx, cy) in ((1, pt), (-1, q)):
        r = 3 * smp["pp"]; hit = False
        for j in range(1, 8):
            x, y = cx + sg * ex * r * j / 7, cy + sg * ey * r * j / 7
            if not S.clear_at(g, x, y, smp["layer"], smp["ok"], 0.1):
                hit = True; break
        sides += hit
    return sides <= 1


def load(rt, inp):
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    b = ap.parse_board(rt)
    on = {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}
    nid = {n: i for i, n in enumerate(b["nets"])}
    return b, bundles, ap._segs_by_net(b), S.build_grid(b), on, nid


E = ROOT / "runs/builder/e270"
V = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
res = {}
tot = defaultdict(lambda: defaultdict(float))
L = ["# E273 d1 (informational): spread mm by class (a obstacle between, b unequal pitch, c gap<2x limit, d other); designer kept mm and share with obstacles on at most one side"]
for n in sorted(p.name for p in E.iterdir() if (p / "s0/routed.kicad_pcb").exists()):
    row = {}
    for tag, root in (("alone", E), ("v40", V)):
        d = root / n / "s0"
        if not (d / "routed.kicad_pcb").exists():
            continue
        inp = E / n / "s0/input.kicad_pcb"
        b, bundles, ob, g, on, nid = load(d / "routed.kicad_pcb", inp)
        c = defaultdict(float)
        for s in samples(bundles, g, ob, on, nid):
            if s["kind"] == "spread":
                c[s["cls"]] += s["w"]
        row[tag] = {k: round(v) for k, v in sorted(c.items())}
        for k, v in c.items():
            tot[tag][k] += v
        if tag == "alone":
            S.RUN = P.RUN = E
            r = P.run(n)
            row["A0_FANOUT"] = round(r["cls"].get("FANOUT", 0))
    try:
        inp = E / n / "s0/input.kicad_pcb"
        bi = ap.parse_board(inp)
        bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
        db = ap.parse_board(e256_lib.norm_path(ap._designer(ROOT, n)))
        dnid = {k: i for i, k in enumerate(db["nets"])}
        dg = S.build_grid(db)
        sm = samples(bundles, dg, ap._segs_by_net(db), set(), dnid)
        kept = [s for s in sm if s["kind"] == "kept"]
        tt = sum(s["w"] for s in kept)
        one = sum(s["w"] for s in kept if one_side(dg, s))
        row["designer_kept_mm"] = round(tt)
        row["designer_one_side_share"] = round(one / max(tt, 1e-9), 2)
        row["designer_spread"] = round(sum(s["w"] for s in sm if s["kind"] == "spread"))
    except Exception as e:
        row["designer_err"] = repr(e)[:100]
    res[n] = row
    L.append(f"- {n.split('__')[-1]}: {json.dumps(row)}")
L.append("TOTAL " + json.dumps({t: {k: round(v) for k, v in c.items()} for t, c in tot.items()}))
(ROOT / "runs/builder/e273").mkdir(parents=True, exist_ok=True)
(ROOT / "runs/builder/e273/d1.md").write_text("\n".join(L) + "\n")
(ROOT / "runs/builder/e273/d1.json").write_text(json.dumps(res, indent=1))
print("\n".join(L)[:3500])
