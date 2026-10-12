"""pcb-6nsn item 3: summarize runs/builder/near-clean/geom.json per island of each open net (writes geom_summary.tsv)."""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "runs/builder/near-clean"
g = json.load(open(OUT / "geom.json"))
isl = json.load(open(OUT / "islands.json"))
fx = {}
lines = ["board\tnet\tisland_pads\tpads_leaving\tpad_detail\tblockers"]
for k, v in isl.items():
    b, r, n = k.split("|")
    if r != "r1" and not (b.startswith("bee") and r == "r2"):
        continue
    fixed = {f["ref"] for f in json.load(open(R / ("data/boards/placement/%s/fixed.json" % b)))["fixed"]}
    for comp in v["fr"]:
        det, leaving, bl = [], 0, {}
        for p in comp["pads"]:
            pr = g[b]["pads"].get(n + "|" + p)
            if pr is None:
                det.append(p + ":?")
                continue
            m = max([L["open_rays"] for L in pr["layers"].values()] or [0])
            leaving += m > 0
            det.append("%s:%s%s" % (p, "/".join("%s%d" % (ln[0], L["open_rays"]) for ln, L in pr["layers"].items()),
                                     "(FIX)" if pr["fixed_part"] else ""))
            for L in pr["layers"].values():
                for ref, c in L["blockers"].items():
                    bl[ref] = bl.get(ref, 0) + c
        bls = ",".join("%s%s=%d" % (a, "(FIX)" if a.split(".")[0] in fixed else "", c)
                       for a, c in sorted(bl.items(), key=lambda x: -x[1])[:6])
        lines.append("\t".join([b[:28], n, str(len(comp["pads"])), str(leaving), " ".join(det[:6]), bls]))
(OUT / "geom_summary.tsv").write_text("\n".join(lines) + "\n")
for l in lines[1:]:
    c = l.split("\t")
    print(c[0][:12], c[1][:14], "pads", c[2], "leave", c[3], "|", c[4][:60], "|", c[5][:50])
for b, v in g.items():
    for c in v["cross"]:
        print("X", b[:10], c["net"][:12], c["dist"], {k: len(x) for k, x in c["crossed"].items()})
