"""pcb-15lw PART 1: for each open connection of the unclean early-finishing boards in stored v34 runs, which wires of
predicted bundles cross its corridor. Writes runs/builder/grouping-model/w2/part1.{json,md}. Prints one JSON line."""
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402
from router.fr_keepout import fallback  # noqa: E402

OUT = ROOT / "runs/builder/grouping-model/w2"
OUT.mkdir(parents=True, exist_ok=True)
TARGETS = {"Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4", "hm-mod-rpi-rtc_hm-mod-rpi-rtc",
           "mppt-2420-hc_mppt-2420-hc", "pwm-2420-lus_pwm-2420-lus", "LiPoSensor_lipo_sensor"}


def seg_dist(p, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def seg_seg(a, b, c, d):
    """min distance between segments ab, cd (0 if they cross)."""
    def ccw(p, q, r):
        return (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0])
    if ccw(a, c, d) * ccw(b, c, d) < 0 and ccw(a, b, c) * ccw(a, b, d) < 0:
        return 0.0
    return min(seg_dist(a, c, d), seg_dist(b, c, d), seg_dist(c, a, b), seg_dist(d, a, b))


jobs = []
for i in (1, 2, 3):
    rd = ROOT / f"runs/eval/fr-keepout@v34-e9-r{i}/dev-v2-rs"
    for ln in open(rd / "results.jsonl"):
        r = json.loads(ln)
        bid = r["board"].removeprefix("pcbench__")
        if bid in TARGETS:
            jobs.append((bid, f"dev-v2 r{i}", r, rd / r["board"] / "s0", "input.kicad_pcb"))
for i in (1, 2):
    rd = ROOT / f"runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r{i}/place-v2-rs"
    for ln in open(rd / "rows.jsonl"):
        r = json.loads(ln)
        bid = r["board"].removeprefix("pcbench__")
        if bid in TARGETS:
            jobs.append((bid, f"place-v2 r{i}", r, rd / r["board"], "placed.kicad_pcb"))

rows = []
for bid, tag, r, bd, inp in jobs:
    t = r["tiers"]
    row = {"board": bid, "run": tag, "clean": bool(t.get("clean_pass")), "opens": t["detail"].get("unconnected_legal"),
           "open_list": []}
    rows.append(row)
    if row["clean"]:
        continue
    try:
        dj = OUT / f"dump_{bid[:12]}_{tag.replace(' ', '_')}.json"
        subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/gm_w2_dump.py"), str(bd / inp),
                        str(bd / "routed.kicad_pcb"), str(dj)], capture_output=True, text=True, timeout=180, cwd=str(ROOT))
        dm = json.load(open(dj))
        res = drc.run(bd / "routed.kicad_pcb", rules_from=bd / inp, severity_overrides=metrics.POLICY, return_report=True)
        pos = fallback.connections_pos(res["report"])
        bnet = {}
        for k, b in enumerate(dm["bundles"]):
            for n in b["nets"]:
                bnet[n] = k
        tw = statistics.median([x[5] for x in dm["tracks"]]) if dm["tracks"] else 0.2
        gap = dm["min_clear"] or 0.15
        hw = tw / 2 + 2 * gap
        for net, _, _, pa, pb in pos:
            cross = {}
            for ly, x1, y1, x2, y2, w, n in dm["tracks"]:
                if n == net:
                    continue
                if seg_seg(pa, pb, (x1, y1), (x2, y2)) < hw + w / 2:
                    cross.setdefault(ly, []).append(n)
            vias = sum(1 for x, y, w, n in dm["vias"] if n != net and seg_dist((x, y), pa, pb) < hw + w / 2)
            allw = [n for v in cross.values() for n in v]
            inb = [n for n in allw if n in bnet]
            row["open_list"].append({"net": net, "len": round(math.dist(pa, pb), 2), "layers": {k: len(v) for k, v in cross.items()},
                                     "vias": vias, "wires": len(allw), "in_bundle": len(inb),
                                     "bundles": sorted({bnet[n] for n in inb}), "bundle_nets": sorted(set(inb))[:4]})
        row["nbundles"] = len(dm["bundles"])
    except Exception as e:  # noqa: BLE001
        row["err"] = f"{type(e).__name__}: {str(e)[:80]}"
# qualify
byb = {}
for r in rows:
    byb.setdefault(r["board"], []).append(r)
qual = {}
for b, rs in byb.items():
    unclean = [r for r in rs if not r["clean"]]
    qual[b] = bool(unclean) and all(any(o["in_bundle"] for o in r["open_list"]) for r in unclean) and not any("err" in r for r in unclean)
(OUT / "part1.json").write_text(json.dumps({"rows": rows, "qualifies": qual}, indent=0))
md = ["| board | run | opens | drc open | crossed wires per open | of which in a predicted bundle | bundles | err |", "|---|---|---|---|---|---|---|---|"]
for r in rows:
    ol = r["open_list"]
    md.append(f"| {r['board'][:28]} | {r['run']} | {r['opens']} | {len(ol)} | {[o['wires'] for o in ol]} | "
              f"{[o['in_bundle'] for o in ol]} | {[o['bundles'] for o in ol]} | {r.get('err', '')} |")
(OUT / "part1.md").write_text("\n".join(md) + "\n")
print(json.dumps({"rows": len(rows), "qualifies": qual}))
