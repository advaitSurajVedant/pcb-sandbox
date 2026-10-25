"""E084 step 2: per board, the network's via-probability map per net -> runs/builder/e084/b/cache/<board>.npz-like pickle.
usage: uv run python scripts/e084_cache.py <board-short>
Extracts the board model with system python (pcbnew), then runs the E076 network (torch) on each net's crop.
Cache: pickle {net: (ox, oy, S, k, p(64x64 via prob))} plus grid {W,H,T,x0,y0}."""
import json
import pickle
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
short = sys.argv[1]
d = Path("runs/builder/e084/b/cache")
d.mkdir(parents=True, exist_ok=True)
inp = "runs/eval/fr-keepout@v40-e11-r3/dev-v2-rs2/pcbench__%s/s0/input.kicad_pcb" % short
mj = d / (short + ".m.json")
if not mj.exists():
    r = subprocess.run(["/usr/bin/python3", "-m", "router.learn.corridor.pencache", "extract", inp, str(mj)],
                       capture_output=True, text=True, timeout=300)
    if r.returncode:
        print(r.stderr[-300:])
        sys.exit(1)
from router.learn.corridor.prior import Prior, board_maps, net_crop  # noqa: E402
from router.plan.traffic import build_grid  # noqa: E402

m = json.load(open(mj))
g = build_grid(m)
bm = board_maps(m, g)
pr = Prior("runs/builder/e076/train/t1/model.pt", "cpu")
crops = {}
for n in sorted({c["net"] for c in m["conns"]}):
    c = net_crop(bm, g, n)
    if c is not None:
        crops[n] = c
P = pr.predict([c[0] for c in crops.values()])
out = {"grid": {k: g[k] for k in ("W", "H", "T", "x0", "y0")}, "nets": {}}
for (n, (_, (ox, oy, S, k))), p in zip(crops.items(), P):
    out["nets"][n] = (ox, oy, S, k, p[2].astype("float32"))
pickle.dump(out, open(d / (short + ".pkl"), "wb"))
print(short, len(out["nets"]), "nets", out["grid"])
