"""usage: e059_core_only.py <step>: core alone (no Freerouting) on the 9 E059 boards; one line per board, rows to
runs/builder/bundle-core/<step>/core_only.txt. Informational."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
step = sys.argv[1]
out = ROOT / "runs/builder/bundle-core" / step
out.mkdir(parents=True, exist_ok=True)
ids = sorted(p.name for s in ("a", "b") for p in (ROOT / "runs/builder/bundle-core/e059" / s).glob("pcbench__*"))
rows = []
for bid in ids:
    src = ROOT / "runs/suites/dev-v2" / bid / "input.kicad_pcb"
    dst = out / bid / "core.kicad_pcb"
    dst.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, "-m", "router.bundle_core", str(src), str(dst), "300", "0", "--core-only"],
                       capture_output=True, text=True, cwd=ROOT)
    try:
        s = json.loads(r.stdout.strip().splitlines()[-1])
        rows.append("%s found=%s made=%s walls_off=%s why=%s" % (bid[9:40], s.get("ribbon_conns"), s.get("core_total"),
                                                                 s.get("walls_off"), s.get("left_reasons")))
    except Exception:
        rows.append("%s FAIL %r" % (bid, r.stderr[-150:]))
(out / "core_only.txt").write_text("\n".join(rows) + "\n")
print("\n".join(rows))
