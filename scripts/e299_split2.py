"""E299 step 7: split karabas legalize deletions near a lane by lane part: (a) in board.dsn as fixed, (b) trimmed, (c) RIBD_0/1.
usage: uv run python scripts/e299_split.py  -> <=20 lines; json in runs/builder/e299/karabas/split.json"""
import json, math, re, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.argv = ["x", "karabas"]
src = (ROOT / "scripts/e299_legal_diff.py").read_text().replace("\nmain(sys.argv[1])", "\n")
ns = {"__name__": "ld", "__file__": str(ROOT / "scripts/e299_legal_diff.py")}
exec(compile(src, "ld", "exec"), ns)
items, segd, sd = ns["items"], ns["segd"], ns["sd"]
d = ROOT / "runs/builder/e299/karabas"
lanes = json.loads((d / "fr-work/lanes.json").read_text())
txt = (d / "fr-work/board.dsn").read_text()
fixed = []
for m in re.finditer(r"\(wire \(path (\S+) (\d+)\s+([^)]*)\)\(net ([^)]*)\)\(type fix\)", txt):
    n = [float(v) for v in m.group(3).split()]
    p = [(n[i] / 1000, -n[i + 1] / 1000) for i in range(0, len(n) - 1, 2)]
    for i in range(len(p) - 1):
        fixed.append(dict(a=p[i], b=p[i + 1], layer=m.group(1)))
lsegs = []
for l in lanes:
    for i in range(len(l["pts"]) - 1):
        s = dict(a=tuple(l["pts"][i]), b=tuple(l["pts"][i + 1]), w=l["w"], layer=l["layer"], net=l["net"])
        mid = ((s["a"][0] + s["b"][0]) / 2, (s["a"][1] + s["b"][1]) / 2)
        infix = any(sd(mid, f["a"], f["b"]) < 0.06 for f in fixed)
        ribd = "RIBD_0" in l["net"].upper() or "RIBD_1" in l["net"].upper()
        s["cls"] = "c RIBD_0/1 absent" if ribd else ("a in dsn fixed" if infix else "b trimmed")
        lsegs.append(s)
print("lane segs by class:", dict(collections.Counter(s["cls"] for s in lsegs)))
print("lane nets:", [l["net"] for l in lanes])
imp = items(d / "stages/02-import.kicad_pcb")
leg = items(d / "stages/03-legalize.kicad_pcb")
inp = {i["key"] for i in items(d / "input.kicad_pcb")}
rib = items(d / "stages/01-ribbons.kicad_pcb")
lane = {i["key"] for i in rib if i["key"] not in inp}
lk = {i["key"] for i in leg}
gone = [g for g in imp if g["key"] not in lk and g["key"] not in inp and g["key"] not in lane]
oth = []
cnt = collections.Counter()
mm = collections.Counter()
sh = collections.Counter()
for g in gone:
    best = None
    for s in lsegs:
        if s["layer"] != g["layer"] and g["layer"] != "*":
            continue
        gap = segd(g, s) - g["w"] / 2 - s["w"] / 2
        if best is None or gap < best[0]:
            best = (gap, s)
    if best and best[0] < 0.35:
        c = best[1]["cls"] + (" | same" if g["net"] == best[1]["net"] else " | other")
        if best[0] < 0 and g["net"] != best[1]["net"]:
            oth.append((g["net"], best[1]["net"], best[1]["cls"], g["layer"], round(g["w"], 3), round(best[1]["w"], 3), round(best[0], 3)))
        cnt[c] += 1
        mm[c] += math.dist(g["a"], g["b"])
        if best[0] < 0:
            sh[c] += 1
print("deleted near lane:", dict(cnt), "mm", {k: round(v) for k, v in mm.items()}, "overlap(gap<0):", dict(sh))
json.dump(dict(cnt=cnt, mm=mm, short=sh, other=oth), open(d / "split2.json", "w"))
