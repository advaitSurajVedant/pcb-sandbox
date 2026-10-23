"""usage: scripts/bundle_core_e2e.py <board id> [budget_s]: end-to-end core + v40 hand-off on one dev-v2 board, then DRC.
Prints one JSON line (informational numbers); files in runs/builder/bundle-core/step2/<id>/."""
import collections
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
bid = sys.argv[1]
budget = sys.argv[2] if len(sys.argv) > 2 else "300"
wd = ROOT / "runs/builder/bundle-core/step2" / bid
wd.mkdir(parents=True, exist_ok=True)
src = ROOT / "runs/suites/dev-v2" / bid / "input.kicad_pcb"
out = wd / "out.kicad_pcb"
r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", str(src), str(out), budget, "0"],
                   capture_output=True, text=True, cwd=ROOT)
try:
    st = json.loads(r.stdout.strip().splitlines()[-1])
except Exception:
    print(json.dumps({"board": bid, "fail": r.stderr[-200:]}))
    sys.exit(1)
subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error",
                "--output", str(wd / "drc.json"), str(out)], capture_output=True, text=True)
d = json.loads((wd / "drc.json").read_text())
c = collections.Counter(v["type"] for v in d["violations"])
print(json.dumps({"board": bid, "core_total": st.get("core_total"), "ribbon_conns": st.get("ribbon_conns"),
                  "handoff_rc": st.get("handoff_rc"), "drc": dict(c), "unconnected": len(d.get("unconnected_items", []))}))
