"""Core stage alone at budget 600 on boards given by id; appends a markdown row per board to the out file.
usage: python3 scripts/bundle_core_step6_core.py <out.md> <id>..."""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/home/advait/pcb-sandbox")
out = Path(sys.argv[1])
for bid in sys.argv[2:]:
    src = ROOT / "runs/suites/dev-v2" / bid / "input.kicad_pcb"
    work = out.parent / bid
    work.mkdir(parents=True, exist_ok=True)
    t = time.time()
    r = subprocess.run([sys.executable, "-m", "router.bundle_core", str(src), str(work / "core_stage.kicad_pcb"),
                        "600", "0", "--core-only"], capture_output=True, text=True, cwd=ROOT)
    (work / "core6.log").write_text(r.stdout + r.stderr)
    m = re.search(r"BUNDLE_CORE_SUMMARY (\{.*\})", r.stdout)
    s = json.loads(m.group(1)) if m else {"err": r.stderr[-200:]}
    st = {}
    for line in r.stdout.splitlines():
        if line.startswith("{"):
            try:
                st = json.loads(line)
            except Exception:
                pass
    row = "| %s | %s | %s | %s | freed_made=%s remade=%s handed=%s | %d |\n" % (
        bid.replace("pcbench__", ""), s.get("found"), s.get("made"), json.dumps(s.get("handed_off")),
        st.get("freed_made"), st.get("dropped_remade"), st.get("dropped_handed"), time.time() - t)
    with open(out, "a") as f:
        f.write(row)
