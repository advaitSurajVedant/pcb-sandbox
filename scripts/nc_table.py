"""pcb-6nsn items 1-2: one row per open connection of the 7 near-clean boards (stored files only).
Writes runs/builder/near-clean/table.tsv; prints the rows compactly."""
import json
import math
import re
from pathlib import Path

R = Path(__file__).resolve().parent.parent
OUT = R / "runs/builder/near-clean"
RE = re.compile(r"^(Pad (\S+) |Track |Via |Zone )?\[([^\]]*)\](?: of (\S+))? on (\S+)")
isl = json.load(open(OUT / "islands.json"))
rec = json.load(open(OUT / "recount.json"))
BOARDS = ["DasBlinkinput_Das_Blinkinput", "NavigationThing_NavigationThing", "ThinkerShield_ThinkerShield",
          "bee-light-measurement-matrix_bee-light-measurement-matrix", "clock_cb2",
          "fan_controller_fan_controller", "shutter_Shutter_V4"]


def parse(desc):
    m = re.search(r"\[([^\]]*)\]", desc)
    net = m.group(1) if m else ""
    lay = re.search(r" on (\S+?)(,|$)", desc)
    return net, (lay.group(1) if lay else "?"), desc.split(" [")[0] + (" of " + desc.split(" of ")[1].split(" on ")[0]
                                                                          if " of " in desc else "")


def ref_open(board):
    out = {}
    for r in ("r1", "r2"):
        f = R / ("runs/builder/pool-ref-route/%s/%s/wd/routed_drc.json" % (board, r))
        if not f.exists():
            out[r] = None
            continue
        j = json.load(open(f))
        c = {}
        for u in j.get("unconnected_items", []):
            n = parse(u["items"][0]["description"])[0]
            c[n] = c.get(n, 0) + 1
        out[r] = c
    return out


rows = []
for b in BOARDS:
    ref = ref_open(b)
    for r in ("r1", "r2"):
        d = R / ("runs/eval/placement-v4-place-v2-e7-%s/place-v2/%s/routed_drc.json" % (r, b))
        for u in json.load(open(d)).get("unconnected_items", []):
            a, c = u["items"][0], u["items"][1]
            net, la, ka = parse(a["description"])
            _, lc, kc = parse(c["description"])
            dist = math.hypot(a["pos"]["x"] - c["pos"]["x"], a["pos"]["y"] - c["pos"]["y"])
            key = "%s|%s|%s" % (b, r, net)
            v = isl.get(key, {})
            stage = "FR-UNROUTED" if v and len(v["fr"]) == len(v["routed"]) and len(v["routed"]) > 1 else "OTHER"
            rr = []
            for q in ("r1", "r2"):
                if ref[q] is None:
                    rr.append("NOT READ")
                else:
                    rr.append("REF-OPEN" if ref[q].get(net) else "REF-CLOSED")
            rows.append([b, r, net, ka, la, kc, lc, "%.2f" % dist,
                         "%d" % len(v.get("fr", [])), "%d" % len(v.get("routed", [])), stage, rr[0], rr[1],
                         "%.3f,%.3f" % (a["pos"]["x"], a["pos"]["y"]), "%.3f,%.3f" % (c["pos"]["x"], c["pos"]["y"])])
hdr = ["board", "run", "net", "item_a", "layer_a", "item_b", "layer_b", "dist_mm", "islands_fr_session",
       "islands_final", "stage", "ref_r1", "ref_r2", "pos_a", "pos_b"]
with open(OUT / "table.tsv", "w") as f:
    f.write("\t".join(hdr) + "\n")
    for x in rows:
        f.write("\t".join(x) + "\n")
for x in rows:
    print(x[0][:12], x[1], x[2][:14], x[3][:12], x[4], x[5][:16], x[6], x[7], x[8], x[9], x[10][:5], x[11], x[12])
