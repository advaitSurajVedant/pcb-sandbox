"""pcb-x0cy item 0: run gridroute.py with comp() printing the exception or item count.
usage: gridroute_exc_dbg.py [board]   (default: pcb-r6xi's RX5808 pre_fallback board and conn.json)"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "runs/builder/route-repeat/dbg"
src = (ROOT / "router/fr_keepout/gridroute.py").read_text()
old = """        try:
            got = [it] + list(conn.GetConnectedItems(it, [pcbnew.PCB_TRACE_T, pcbnew.PCB_VIA_T, pcbnew.PCB_PAD_T]))
        except Exception:
            got = [it]
"""
new = """        try:
            got = [it] + list(conn.GetConnectedItems(it, [pcbnew.PCB_TRACE_T, pcbnew.PCB_VIA_T, pcbnew.PCB_PAD_T]))
            print('X0 RETURNS', len(got), file=sys.stderr)
        except Exception as e:
            print('X0 RAISES', type(e).__name__, str(e)[:300], file=sys.stderr)
            got = [it]
"""
assert old in src
out = D / "gridroute_exc_dbg.py"
out.write_text(src.replace(old, new, 1))
c = json.loads((D / "conn.json").read_text())
p = subprocess.run(["/usr/bin/python3", str(out), str(D / "pre.kicad_pcb"), str(D / "x0_out.kicad_pcb"), c["net"], c["ua"], c["ub"],
                    "0.15", "0.0", "0.5", "40"], capture_output=True, text=True)
print("\n".join(line for line in p.stderr.splitlines() if line.startswith("X0")) or p.stderr[-300:])
print(p.stdout[-200:])
