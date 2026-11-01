"""E299 step 5 read: what legalize deleted (import -> legalize snapshot) on a board, split by kind.
usage: uv run python scripts/e299_legal_diff.py karabas  -> prints <=20 lines, details in runs/builder/e299/<b>/legal_diff.json"""
import collections, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import geom, sexpr  # noqa: E402
from router.fr_keepout.legalize import seg_key  # noqa: E402


def items(path):
    t = sexpr.parse_file(path)
    nm = geom.netmap(t)
    out = []
    for c in t:
        h = sexpr.head(c)
        if h == "segment":
            a, b = geom.xy(c, "start"), geom.xy(c, "end")
            w = sexpr.find(c, "width")
            out.append(dict(kind="seg", key=seg_key(c), a=a, b=b, w=float(w[1]) if w else 0.2,
                            layer=str(sexpr.find(c, "layer")[1]), net=geom.net_of(c, nm), uuid=geom.uuid_of(c)))
        elif h == "via":
            out.append(dict(kind="via", key=("via", round(geom.xy(c, "at")[0], 3), round(geom.xy(c, "at")[1], 3)),
                            a=geom.xy(c, "at"), b=geom.xy(c, "at"), w=0.6, layer="*", net=geom.net_of(c, nm), uuid=geom.uuid_of(c)))
    return out


def sd(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = 0 if n == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def segd(s1, s2):
    return min(sd(s1["a"], s2["a"], s2["b"]), sd(s1["b"], s2["a"], s2["b"]), sd(s2["a"], s1["a"], s1["b"]), sd(s2["b"], s1["a"], s1["b"]))


def main(b):
    d = ROOT / "runs/builder/e299" / b
    inp = items(d / "input.kicad_pcb")
    rib = items(d / "stages/01-ribbons.kicad_pcb")
    imp = items(d / "stages/02-import.kicad_pcb")
    leg = items(d / "stages/03-legalize.kicad_pcb")
    ibase = {i["key"] for i in inp}
    lane = {i["key"] for i in rib if i["key"] not in ibase}
    print(f"input copper {len(inp)}; ribbons adds {len(lane)} lane items; import {len(imp)}; legalize {len(leg)}")
    lanes_in_imp = [i for i in imp if i["key"] in lane]
    print(f"lane items present after import: {len(lanes_in_imp)} of {len(lane)}")
    lkeys = collections.Counter(i["key"] for i in leg)
    gone = [i for i in imp if i["key"] not in lkeys and i["key"] not in ibase]
    lanes_all = [i for i in imp if i["key"] in lane]
    print(f"deleted by legalize (by geometry): {len(gone)}")
    cls = collections.Counter()
    nets = collections.Counter()
    for g in gone:
        if g["key"] in lane:
            c = "lane copper"
        else:
            near = [l for l in lanes_all if l["layer"] == g["layer"] or "*" in (l["layer"], g["layer"])]
            dl = min((segd(g, l) - g["w"] / 2 - l["w"] / 2 for l in near if l["net"] != g["net"]), default=9)
            c = "FR wire near lane (<0.35mm gap)" if dl < 0.35 else "FR wire vs other wire/other"
        cls[c] += 1
        nets[g["net"]] += 1
    for k, v in cls.items():
        print(f"  {k}: {v}")
    print("  top nets:", nets.most_common(5))
    lens = sum(math.hypot(i["a"][0] - i["b"][0], i["a"][1] - i["b"][1]) for i in gone)
    print(f"  deleted length {lens:.0f} mm")
    (d / "legal_diff.json").write_text(json.dumps(dict(cls=cls, nets=nets.most_common(20), lane_total=len(lane))))


main(sys.argv[1])
