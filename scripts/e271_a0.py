"""E271 A0: split ALONE FANOUT mm (E270 boards) into: via<=3mm of pad / other exit side / same side spreads. Informational."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as S, e268_parts as P
ap, ROOT = S.ap, S.ROOT
E = ROOT / "runs/builder/e270"
S.RUN = P.RUN = E
out = {}; T = defaultdict(float)
for n in sorted(p.name for p in E.iterdir() if (p / "s0/routed.kicad_pcb").exists()):
    r = P.run(n)
    b = ap.parse_board(E / n / "s0/routed.kicad_pcb"); ob = ap._segs_by_net(b)
    cls = defaultdict(float)
    for pr in r["pairs"]:
        if pr["cls"] != "FANOUT": continue
        px, py = pr["part_xy"]; dirs = []; via = False
        for net in pr["pair"]:
            pads = [q for q in b["pads"] if b["nets"][q[7]] == net]
            if not pads: continue
            q = min(pads, key=lambda q: math.hypot(q[0]-px, q[1]-py))
            if any(b["nets"][v[4]] == net and math.hypot(v[0]-q[0], v[1]-q[1]) < 3 for v in b["vias"]): via = True
            best = None
            for s in ob.get(net, []):
                for a, c in ((0, 2), (2, 0)):
                    d = math.hypot(s[a]-q[0], s[a+1]-q[1])
                    if d < 0.8 and (best is None or d < best[0]): best = (d, s[c]-s[a], s[c+1]-s[a+1])
            if best: dirs.append(best[1:])
        if via: k = "layer change <3mm"
        elif len(dirs) == 2:
            l0, l1 = math.hypot(*dirs[0]), math.hypot(*dirs[1])
            dot = (dirs[0][0]*dirs[1][0] + dirs[0][1]*dirs[1][1]) / max(l0*l1, 1e-9)
            k = "other exit side" if dot < 0 else "same side spreads"
        else: k = "unknown"
        cls[k] += pr["mm"]
    out[n] = dict(cls); 
    for k, v in cls.items(): T[k] += v
L = ["# E271 s1 part A0 (informational): ALONE FANOUT mm by cause"]
for n, c in out.items(): L.append(f"- {n}: " + ", ".join(f"{k} {v:.0f}" for k, v in c.items()))
L.append("TOTAL " + ", ".join(f"{k} {v:.0f}" for k, v in T.items()) + f" / {sum(T.values()):.0f}")
(ROOT / "runs/builder/e271/a0.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
