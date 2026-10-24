"""usage: scripts/bundle_core_e2e.py <board id> [budget_s] [step dir name]: end-to-end core + v40 hand-off on one dev-v2
board, then DRC; also DRC of v40's stored e11 r1..r3 board for the same board (baseline). Prints one JSON line
(informational numbers); files in runs/builder/bundle-core/<step>/<id>/."""
import collections
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
bid = sys.argv[1]
budget = sys.argv[2] if len(sys.argv) > 2 else "300"
step = sys.argv[3] if len(sys.argv) > 3 else "step3"
wd = ROOT / "runs/builder/bundle-core" / step / bid
wd.mkdir(parents=True, exist_ok=True)


def drc(pcb, name):
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error",
                    "--output", str(wd / name), str(pcb)], capture_output=True, text=True)
    d = json.loads((wd / name).read_text())
    c = collections.Counter(v["type"] for v in d["violations"])
    return dict(c), len(d.get("unconnected_items", []))


src = ROOT / "runs/suites/dev-v2" / bid / "input.kicad_pcb"
out = wd / "out.kicad_pcb"
t0 = time.monotonic()
r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", str(src), str(out), budget, "0"] + sys.argv[4:],
                   capture_output=True, text=True, cwd=ROOT)
dt = int(time.monotonic() - t0)
(wd / "core.log").write_text(r.stdout + "\n" + r.stderr[-2000:])
try:
    st = json.loads(r.stdout.strip().splitlines()[-1])
except Exception:
    print(json.dumps({"board": bid, "fail": r.stderr[-200:]}))
    sys.exit(1)
summ = [ln for ln in r.stdout.splitlines() if ln.startswith("BUNDLE_CORE_SUMMARY ")]
summ = json.loads(summ[-1].split(" ", 1)[1]) if summ else None
c, unc = drc(out, "drc.json")
base = []
for i in (1, 2, 3):
    p = ROOT / f"runs/eval/fr-keepout@v40-e11-r{i}/dev-v2-rs2" / bid / "s0/routed.kicad_pcb"
    if p.exists():
        base.append(drc(p, f"v40_r{i}_drc.json"))
print(json.dumps({"board": bid, "summary": summ, "core_s": st.get("runtime_s"), "total_s": dt,
                  "handoff_rc": st.get("handoff_rc"), "spaces_end": st.get("spaces_end"), "spaces_c": st.get("spaces_c"), "spaces_w": st.get("spaces_w"), "drc": c, "unconnected": unc,
                  "v40_r123": [[b[0], b[1]] for b in base]}))
