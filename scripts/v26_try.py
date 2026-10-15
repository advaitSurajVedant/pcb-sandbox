"""pcb-4mam: route one dev-v2 board with fr-keepout under the staged e9 rule set, count errors informationally.

usage: python3 scripts/v26_try.py <board id> [budget_s] [extra router flags...]
Work dir runs/builder/pcb-4mam/w/<id>/ ; prints one JSON line. Counted = DRC errors (POLICY) not in input.designer.json
(same type and same item uuids), plus unconnected.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402

bid = sys.argv[1]
budget = sys.argv[2] if len(sys.argv) > 2 else "300"
extra = sys.argv[3:]
rs = ROOT / "runs/referee/pcb-mrxc/rs/dev-v2" / bid
w = ROOT / "runs/builder/pcb-4mam/w" / bid
w.mkdir(parents=True, exist_ok=True)
inp = w / "input.kicad_pcb"
shutil.copyfile(ROOT / "data/boards" / bid / "input.kicad_pcb", inp)
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copyfile(rs / f"input{ext}", w / f"input{ext}")
out = w / "out.kicad_pcb"
t = time.monotonic()
p = subprocess.run([sys.executable, "-m", "router.fr_keepout", str(inp), str(out), budget, "0"] + extra,
                   capture_output=True, text=True, cwd=ROOT)
rt = round(time.monotonic() - t, 1)
info = {}
try:
    info = json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
except Exception:
    pass
(w / "route.json").write_text(json.dumps(info))
r = drc.run(out, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
des = json.load(open(rs / "input.designer.json"))["errors"]
dset = {(e["type"], tuple(e["items"])) for e in des}
cnt = {}
for v in r["report"].get("violations") or []:
    if v.get("severity") != "error" or drc._is_excluded(v) or v.get("type") in metrics.ENV_TYPES:
        continue
    key = (v["type"], tuple(sorted(i.get("uuid") or "" for i in v.get("items") or [])))
    if key in dset:
        continue
    cnt[v["type"]] = cnt.get(v["type"], 0) + 1
print(json.dumps({"board": bid, "rc": p.returncode, "runtime_s": rt, "shorts": r["shorts"],
                  "unconnected": r["unconnected"], "counted": sum(cnt.values()), "by_type": cnt,
                  "repair": info.get("repair")}))
