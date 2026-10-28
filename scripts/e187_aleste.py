"""E187 step 3 (informational): Aleste past the old fallback cap, 540 s."""
import json, os, shutil, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
from router.fr_keepout import fallback
from eval import drc, metrics
src = ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0"
w = ROOT / "runs/e187/Aleste"
shutil.rmtree(w, ignore_errors=True)
w.mkdir(parents=True)
for suf in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    shutil.copy(src / ("routed" + suf), w / ("routed" + suf))
    shutil.copy(src / ("input" + suf), w / ("input" + suf))
inp = w / "input.kicad_pcb"
fallback.PROGRESS_LOOP = True
fallback.MAX_TRIES = 8
t0 = time.monotonic()
info = fallback.fallback(w / "routed.kicad_pcb", inp, t0 + 540)
r = drc.run(w / "routed.kicad_pcb", rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
b = info.pop("batches", None)
out = {"replay_s": round(time.monotonic() - t0, 1), "info": info, "batches": b,
       "unconnected": r.get("unconnected"), "drc": {k: v for k, v in r.items() if k != "report"}}
(ROOT / "runs/e187/replay_aleste.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps({k: out[k] for k in ("replay_s", "info", "unconnected")}, default=str)[:900])
