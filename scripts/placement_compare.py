"""compare.tsv: placement (default placement-v2) vs the reference, one row per place-v1 board (informational).
usage: uv run python scripts/placement_compare.py [PLACED_DIR=runs/builder/placement-v2] [OUT=runs/builder/placement-v3/compare.tsv]
Measures (free parts only for geometry; HPWL over all nets with >=2 pads, definition of placer.result_hpwl):
 hpwl, bbox area of free boxes, fill = sum of free box areas / bbox area, gap_min / gap_med = nearest-neighbour gap between
 free boxes (same side), rudy_peak / rudy_p95 = RUDY on a 1 mm grid (nets <= BIG_NET pads, 0.4 mm track pitch, board's Cu layers),
 router seconds of the Referee draft run (placed) and of route.jsonl (reference)."""
import json
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import pcb_ops  # noqa: E402
from router.place.placer import BIG_NET  # noqa: E402

PLACED = Path(sys.argv[1] if len(sys.argv) > 1 else R / "runs/builder/placement-v2")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else R / "runs/builder/placement-v3/compare.tsv")
DATA = R / "data/boards/placement"
PITCH = 0.4


def pose(dump):
    """per free part: world box and pads at its current pose; fixed pads as given."""
    pts = defaultdict(list)
    boxes = []
    for p in dump["parts"]:
        if not p["free"]:
            for n, x, y in p["pads"]:
                pts[n].append((x, y))
            continue
        r = int(round(p["rot0"] / 90.0)) % 4
        v = p["var"][r]
        b = v["box"]
        boxes.append((p["side"], b[0] + p["x"], b[1] + p["y"], b[2] + p["x"], b[3] + p["y"]))
        for n, x, y in v["pads"]:
            pts[n].append((p["x"] + x, p["y"] + y))
    return pts, boxes


def layers(pcb):
    txt = Path(pcb).read_text(errors="ignore")[:6000]
    n = len(re.findall(r'\(\d+\s+"[^"]*\.Cu"', txt))
    return max(n, 2)


def metrics(pcb, fixed, area_bbox):
    d = pcb_ops.dump(str(pcb), str(fixed))
    pts, boxes = pose(d)
    hp, nets = 0.0, []
    for n, pp in pts.items():
        if len(pp) < 2:
            continue
        a = np.array(pp)
        w, h = a[:, 0].max() - a[:, 0].min(), a[:, 1].max() - a[:, 1].min()
        hp += w + h
        if len(pp) <= BIG_NET:
            nets.append((a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max()))
    B = np.array([b[1:] for b in boxes])
    bb = (B[:, 0].min(), B[:, 1].min(), B[:, 2].max(), B[:, 3].max())
    area = (bb[2] - bb[0]) * (bb[3] - bb[1])
    fill = float(((B[:, 2] - B[:, 0]) * (B[:, 3] - B[:, 1])).sum() / max(area, 1e-9))
    gaps = []
    for i, (s, *bi) in enumerate(boxes):
        best = np.inf
        for j, (t, *bj) in enumerate(boxes):
            if i == j or s != t:
                continue
            dx = max(bj[0] - bi[2], bi[0] - bj[2], 0.0)
            dy = max(bj[1] - bi[3], bi[1] - bj[3], 0.0)
            best = min(best, float(np.hypot(dx, dy)))
        if np.isfinite(best):
            gaps.append(best)
    x0, y0, x1, y1 = area_bbox
    g = 1.0
    W, H = int(np.ceil(x1 - x0)) + 1, int(np.ceil(y1 - y0)) + 1
    dem = np.zeros((H, W))
    for ax, ay, bx_, by in nets:
        w, h = max(bx_ - ax, 0.2), max(by - ay, 0.2)
        i0, i1 = max(int((ax - x0) // g), 0), min(int((bx_ - x0) // g), W - 1)
        j0, j1 = max(int((ay - y0) // g), 0), min(int((by - y0) // g), H - 1)
        if i1 < i0 or j1 < j0:
            continue
        dem[j0:j1 + 1, i0:i1 + 1] += (w + h) / (w * h) * g * g
    cap = layers(pcb) * g * g / PITCH
    r = dem / cap
    used = r[r > 0]
    return dict(hpwl=hp, area=area, fill=fill, gap_min=min(gaps) if gaps else -1,
                gap_med=float(np.median(gaps)) if gaps else -1, rudy_peak=float(r.max()),
                rudy_p95=float(np.percentile(r, 95)), rudy_mean_used=float(used.mean()) if used.size else 0.0)


def one(b):
    fixed = DATA / b / "fixed.json"
    d0 = pcb_ops.dump(str(DATA / b / "input.kicad_pcb"), str(fixed))
    pts = np.array([pt for ring in d0["area"] for pt in ring])
    ab = (pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max())
    out = {"board": b, "free": sum(p["free"] for p in d0["parts"])}
    for tag, pcb in (("v", PLACED / b / "placed.kicad_pcb"), ("ref", DATA / b / "reference.kicad_pcb")):
        for k, v in metrics(pcb, fixed, ab).items():
            out[k + "_" + tag] = v
    return out


def main():
    man = json.load(open(R / "data/manifests/place-v1.json"))
    boards = [x if isinstance(x, str) else (x.get("board") or x.get("name") or x.get("id")) for x in man["boards"]]
    rs_ref = {}
    for f in ("route.jsonl", "reserve_route.jsonl"):
        for ln in open(R / "runs/builder/pl" / f):
            r = json.loads(ln)
            rs_ref[r["board"]] = r
    rs_v = {}
    for ln in open(R / "runs/eval/placement-v2-place-v1-draft/place-v1/rows.jsonl"):
        r = json.loads(ln)
        rs_v[r["board"]] = r
    with ThreadPoolExecutor(6) as ex:
        rows = list(ex.map(one, boards))
    for r in rows:
        b = r["board"]
        t = rs_v.get(b, {}).get("tiers", {})
        r["router_s_v"] = t.get("T5_runtime_s")
        r["T2_v"] = t.get("T2_legal_completion")
        r["router_s_ref"] = rs_ref.get(b, {}).get("wall_s")
        r["T2_ref"] = rs_ref.get(b, {}).get("T2")
        r["hpwl_ratio"] = r["hpwl_v"] / r["hpwl_ref"]
        r["area_ratio"] = r["area_v"] / r["area_ref"]
    keys = list(rows[0])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w") as f:
        f.write("\t".join(keys) + "\n")
        for r in rows:
            f.write("\t".join(("%.4g" % r[k]) if isinstance(r[k], float) else str(r[k]) for k in keys) + "\n")
    print(json.dumps({"rows": len(rows), "out": str(OUT)}))


main()
