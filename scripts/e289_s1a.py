"""E289 part A: lane mm lost per stage and reason (informational). usage: e289_s1a.py -> runs/builder/e289/s1a.{md,json}"""
import sys, json, math, glob, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sp = importlib.util.spec_from_file_location("ap", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp)
sys.modules["ap"] = ap
sp.loader.exec_module(ap)
E = ROOT / "runs/builder/e284/full"
CL = 0.35  # point within this of a foreign wire = clash candidate


def dseg(px, py, s):
    dx, dy = s[2] - s[0], s[3] - s[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - s[0]) * dx + (py - s[1]) * dy) / L2))
    return math.hypot(px - s[0] - t * dx, py - s[1] - t * dy)


def near(by, net, x, y, r):
    return any(dseg(x, y, s) < r for s in by.get(net, []))


def run(pre, arm):
    lanes = json.load(open(E / pre / arm / "fr-work/lanes.json"))
    files = sorted(glob.glob(str(E / pre / arm / "stages/*.kicad_pcb")))[:4]
    st = []
    for f in files:
        b = ap.parse_board(f)
        st.append((Path(f).stem, ap._segs_by_net(b), {b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)}))
    pts = []
    for l in lanes:
        p = l["pts"]
        for i in range(len(p) - 1):
            L = math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])
            n = max(1, int(L / 0.25))
            for k in range(n):
                t = (k + .5) / n
                pts.append((l["net"], p[i][0] + t * (p[i + 1][0] - p[i][0]), p[i][1] + t * (p[i + 1][1] - p[i][1]), L / n))
    alive = [True] * len(pts)
    res = {"laid": sum(q[3] for q in pts)}
    for si in range(1, len(st)):
        name, by, opn = st[si]
        pby, popn = st[si - 1][1], st[si - 1][2]
        r = {"clash": 0.0, "dangling": 0.0, "other": 0.0, "clash_nets": {}, "kept": 0.0}
        for i, (net, x, y, mm) in enumerate(pts):
            if not alive[i]:
                continue
            ok = near(by, net, x, y, 0.1)
            if ok:
                r["kept"] += mm
                continue
            alive[i] = False
            if si == 1:
                r["other"] += mm
                continue
            hit = [n for n in pby if n != net and near(pby, n, x, y, CL)]
            if hit:
                r["clash"] += mm
                for n in hit:
                    r["clash_nets"][n] = r["clash_nets"].get(n, 0) + mm
            elif net in opn:
                r["dangling"] += mm
            else:
                r["other"] += mm
        r["clash_nets"] = [(n, round(v, 1)) for n, v in sorted(r["clash_nets"].items(), key=lambda a: -a[1])[:3]]
        res[name] = {k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()}
    return res


out = {"karabas/gated": run("karabas", "gated"), "srambo/all": run("srambo", "all")}
(ROOT / "runs/builder/e289").mkdir(parents=True, exist_ok=True)
(ROOT / "runs/builder/e289/s1a.json").write_text(json.dumps(out, indent=1))
L = ["# E289 s1a lane mm lost per stage (informational)",
     "stage 01-ribbons is the start; first stage after: other = not in Freerouting import (cut back, not restored); later: clash = foreign wire within %.2f mm at previous stage" % CL]
for k, v in out.items():
    L.append("\n## %s laid %.0f mm" % (k, v["laid"]))
    for s, r in v.items():
        if s != "laid":
            L.append("- %s: kept %s | lost clash %s, dangling %s, other %s | clash nets %s" % (s, r["kept"], r["clash"], r["dangling"], r["other"], r["clash_nets"]))
(ROOT / "runs/builder/e289/s1a.md").write_text("\n".join(L))
print("\n".join(L)[:1800])
