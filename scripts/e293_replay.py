"""E293 step 1 part A+C: replay the stub cleaner on srambo's stage-08 snapshot (informational).
usage: e293_replay.py -> runs/builder/e293/s1.md"""
import json, math, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import geom, sexpr  # noqa: E402
from router.fr_keepout import dangling, legalize, lane_ribbon  # noqa: E402

W = ROOT / "runs/builder/e291/full/srambo/all"
O = ROOT / "runs/builder/e293"
O.mkdir(parents=True, exist_ok=True)
lanes = json.load(open(W / "fr-work/lanes.json"))
lane_segs = []
for l in lanes:
    p = l["pts"]
    lane_segs += [(l["net"], l["layer"], p[i][0], p[i][1], p[i + 1][0], p[i + 1][1]) for i in range(len(p) - 1)]


def dseg(px, py, s):
    dx, dy = s[4] - s[2], s[5] - s[3]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - s[2]) * dx + (py - s[3]) * dy) / L2))
    return math.hypot(px - s[2] - t * dx, py - s[3] - t * dy)


def lane_mm(f):
    tree = sexpr.parse_file(f)
    nm = geom.netmap(tree)
    by = {}
    for s in lane_segs:
        by.setdefault((s[0], s[1]), []).append(s)
    tot = 0.0
    for c in tree:
        if sexpr.head(c) != "segment":
            continue
        a, b = geom.xy(c, "start"), geom.xy(c, "end")
        key = (geom.net_of(c, nm), str(sexpr.find(c, "layer")[1]))
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if any(dseg(mx, my, s) < 0.05 for s in by.get(key, [])):
            tot += math.dist(a, b)
    return round(tot, 1)


def drc(f):
    dj = O / "drc.json"
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--severity-error", "--format", "json", "-o", str(dj), str(f)], capture_output=True)
    j = json.loads(dj.read_text())
    ty = {}
    for v in j["violations"]:
        ty[v["type"]] = ty.get(v["type"], 0) + 1
    return len(j.get("unconnected_items", [])), ty.get("shorting_items", 0), ty.get("track_dangling", 0) + ty.get("via_dangling", 0), len(j["violations"])


rows = []
snap = {n: W / "stages" / n for n in ("08-fr-ripup.kicad_pcb", "09-dangling.kicad_pcb")}
for n, f in snap.items():
    rows.append((n, lane_mm(f)) + drc(f))
rep = O / "replay"
rep.mkdir(exist_ok=True)
out = rep / "routed.kicad_pcb"
shutil.copy(snap["08-fr-ripup.kicad_pcb"], out)
legalize.LOCKED.update(lane_ribbon.locked_keys(W / "fr-work"))
inp = W / "fr-work/input.kicad_pcb"
t0 = time.monotonic()
info = dangling.clean(out, inp, inp, time.monotonic() + 540, keep_connected=True, lane_keys=set(legalize.LOCKED))
rows.append(("replay(lane-keep-connected)", lane_mm(out)) + drc(out))
md = ["# E293 s1 srambo replay (informational)", "", "info: " + json.dumps({k: v for k, v in info.items() if k != "guard"}) + " guard=" + json.dumps(info.get("guard")),
      "", "| board | lane mm | unconnected | shorts | dangling | drc |", "|---|---|---|---|---|---|"]
md += ["| %s | %s | %s | %s | %s | %s |" % r for r in rows]
(O / "s1.md").write_text("\n".join(md) + "\n")
print("\n".join(md[-5:]))
