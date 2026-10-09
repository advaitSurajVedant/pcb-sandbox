"""pcb-c6x step 1: KiCad DRC on each pcbench unrouted input (upgraded copy). Resumable.
usage: c6x_screen.py <shard> <nshards> [max_seconds]   -> appends rows to runs/builder/c6x/screen.jsonl"""
import csv
import fcntl
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, kicad_py  # noqa: E402

PB = Path.home() / "pcb-data" / "pcbench"
OUT = ROOT / "runs" / "builder" / "c6x" / "screen.jsonl"
COPPER = {"clearance", "shorting_items", "tracks_crossing", "hole_clearance", "hole_to_hole", "copper_edge_clearance",
          "track_width", "via_diameter", "annular_width", "starved_thermal", "track_dangling", "via_dangling",
          "zones_intersect", "isolated_copper", "min_resolved_spokes"}
shard, n = int(sys.argv[1]), int(sys.argv[2])
limit = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
rows = list(csv.DictReader(open(PB / "index.tsv"), delimiter="\t"))
done = set()
if OUT.exists():
    done = {json.loads(ln)["board"] for ln in OUT.read_text().splitlines() if ln.strip()}
T0 = time.time()
for i, r in enumerate(rows):
    b = r["board"]
    if i % n != shard or b in done:
        continue
    if time.time() - T0 > limit:
        break
    row = {"board": b, "tier": r["tier"], "author_repo": r["source_repo"], "layers": int(r["layers"]),
           "nets": int(r["nets"]), "zones": int(r["zones"]), "area_cm2": float(r["area_cm2"]),
           "ref_copper_errors": int(r["ref_copper_errors"])}
    with tempfile.TemporaryDirectory(dir=ROOT / "runs" / "tmp") as td:
        dst = Path(td) / "in.kicad_pcb"
        shutil.copyfile(PB / b / "unrouted.kicad_pcb", dst)
        try:
            src = Path(td) / "orig.kicad_pcb"
            dst.rename(src)
            r = kicad_py.run("resave", str(src), str(dst), timeout=150)
            if not (r.get("ok") and dst.exists()):
                raise RuntimeError("resave: " + json.dumps(r)[:100])
            s = drc.run(dst, timeout=240)
            cop = {t: c.get("error", 0) for t, c in s["by_type"].items() if t in COPPER and c.get("error", 0)}
            row.update(input_errors=sum(cop.values()), input_types=cop, all_errors=s["errors"],
                       unconnected=s["unconnected"])
        except Exception as e:
            row.update(input_errors=None, err=str(e)[:150])
    with open(OUT, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(row) + "\n")
        fcntl.flock(f, fcntl.LOCK_UN)
