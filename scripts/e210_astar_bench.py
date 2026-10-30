"""E210 step 6: time gridroute.py (old vs GRID_FAST=1) on the open connections of a saved stitch snapshot.
usage: uv run python scripts/e210_astar_bench.py <run_dir> <n_conns> [tag]
Writes runs/builder/e210/astar_<board>.json; prints one JSON line."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval import drc, metrics  # noqa: E402
from router.fr_keepout import fallback, keepout  # noqa: E402

run = Path(sys.argv[1])
n = int(sys.argv[2])
src = run / "stages" / "05-stitch.kicad_pcb"
inp = run / "input.kicad_pcb"
minima = keepout.board_minima(inp.with_suffix(".kicad_pro"))
r = drc.run(src, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
if len(sys.argv) > 4:
    os.environ["GRID_PROF"] = "1"
skip = int(sys.argv[3]) if len(sys.argv) > 3 else 0
todo = fallback.connections(r["report"])[skip:][:n]
out = {"board": run.name, "open": len(fallback.connections(r["report"])), "conns": []}
tmp = Path(os.environ.get("TMPDIR", "/tmp"))
for net, ua, ub in todo:
    row = {"net": net}
    for mode in ("old", "fast"):
        env = dict(os.environ)
        env["GRID_TIMING"] = "1"
        if mode == "fast":
            env["GRID_FAST"] = "1"
        dst = tmp / f"bench_{mode}.kicad_pcb"
        t = time.monotonic()
        p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(src), str(dst), net, ua, ub,
                            str(minima["min_track_width"]), str(minima["min_clearance"]),
                            str(minima.get("min_copper_edge_clearance", 0.3)), "120", "grid-legal"],
                           capture_output=True, text=True, env=env)
        row[mode + "_wall"] = round(time.monotonic() - t, 1)
        try:
            res = json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
        except Exception:
            res = {"err": p.stderr[-200:]}
        row[mode + "_phases"] = (p.stderr[-1500:] if os.environ.get("GRID_PROF") else p.stderr.strip().splitlines()[-1][:300]) if p.stderr.strip() else None
        row[mode] = {k: res.get(k) for k in ("ok", "segments", "vias", "expanded", "s", "error", "err")}
        row[mode + "_tracks"] = dst.read_bytes().count(b"(segment") if dst.exists() and res.get("ok") else None
        if dst.exists():
            import hashlib
            segs = sorted(ln.strip() for ln in dst.read_text().splitlines() if ln.strip().startswith(("(segment", "(via", "(start", "(end", "(net ", "(layer ")) )
            row[mode + "_hash"] = hashlib.md5("\n".join(segs).encode()).hexdigest()[:8] if res.get("ok") else None
            dst.unlink()
    out["conns"].append(row)
Path("runs/builder/e210").mkdir(parents=True, exist_ok=True)
Path(f"runs/builder/e210/astar_{run.name[:30]}.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out)[:1800])
