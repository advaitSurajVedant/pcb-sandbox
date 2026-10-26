"""E118: real KiCad DRC per laid net (each net alone on the input board); resumable.
usage: python3 scripts/e118_drc1.py m6s8 [seconds_budget] -> runs/builder/e118/drc1_<tag>.json {net: {type: n}}"""
import collections, json, subprocess, sys, shutil, time
from pathlib import Path
ROOT = Path("/home/advait/pcb-sandbox"); sys.path.insert(0, str(ROOT))
from router.bundle_core import write
tag = sys.argv[1]
budget = float(sys.argv[2]) if len(sys.argv) > 2 else 500
O = ROOT / "runs/builder/e118"
src = ROOT / "runs/builder/e077/e092run/kitspace_120-channel-test-board/arm0/input.kicad_pcb"
rows = json.load(open(O / f"exits_{tag}.json"))
rf = O / f"drc1_{tag}.json"
res = json.load(open(rf)) if rf.exists() else {}
t0 = time.time()
dst = O / f"drc1_{tag}.kicad_pcb"
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copyfile(src.with_suffix(ext), dst.with_suffix(ext))
for n, r in rows.items():
    if n in res or not (r["laid_alone"] and r["exit_kind"] != "none"):
        continue
    if time.time() - t0 > budget:
        break
    write.write_lanes(src, dst, r["lanes"], [(v[0], v[1], n) for v in r["via_pts"]], (0.762, 0.381))
    out = dst.with_suffix(".drc.json")
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(out), str(dst)],
                   capture_output=True, timeout=500)
    c = collections.Counter(x["type"] for x in json.load(open(out))["violations"])
    res[n] = dict(c)
    json.dump(res, open(rf, "w"), indent=1)
todo = [n for n, r in rows.items() if r["laid_alone"] and r["exit_kind"] != "none" and n not in res]
print("done", len(res), "todo", len(todo), "clean", sum(1 for v in res.values() if not v))
