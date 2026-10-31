"""E279 s3 part A: who shorts in the import snapshot? usage: e279_short_who.py <run dir>
Lane copper = segments of 01-ribbons matched by geometry (uuids are regenerated at import)."""
import collections, re, sys
from pathlib import Path
sys.path.insert(0, ".")
from eval import drc
R = Path(sys.argv[1])
SEG = re.compile(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([-\d.]+)\)\s*\(layer "?([\w.]+)"?\)(?:\s*\(net [^)]*\))?\s*\(uuid "?([0-9a-f-]+)', re.S)


def segs(p):
    return [(tuple(round(float(x), 3) for x in m.groups()[:4]), m.group(6), m.group(7))
            for m in SEG.finditer(Path(p).read_text())]


def key(g, l):
    a, b = (g[0], g[1]), (g[2], g[3])
    return (min(a, b), max(a, b), l)


inp = {key(g, l) for g, l, u in segs(R / "alone_in.kicad_pcb")}
lane = {key(g, l) for g, l, u in segs(R / "stages/01-ribbons.kicad_pcb")} - inp
imp = segs(R / "stages/02-import.kicad_pcb")
kind = {u: ("lane" if key(g, l) in lane else ("input" if key(g, l) in inp else "fr")) for g, l, u in imp}
print("segments in import:", len(imp), "lane:", sum(v == "lane" for v in kind.values()), "of", len(lane))
r = drc.run(R / "stages/02-import.kicad_pcb", rules_from=R / "alone_in.kicad_pcb", return_report=True)
rep = r.get("report", r)
cnt = collections.Counter()
for v in rep.get("violations", []):
    t = v.get("type")
    if t not in ("shorting_items", "tracks_crossing", "clearance"):
        continue
    kinds = tuple(sorted(kind.get(i.get("uuid"), "other") for i in v.get("items", [])))
    cnt[(t, kinds)] += 1
for k, n in cnt.most_common(12):
    print(n, k)
