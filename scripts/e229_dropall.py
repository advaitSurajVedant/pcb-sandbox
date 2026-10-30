"""Run e229_dropclash.py once per swap (separate processes: pcbnew objects break on a second load) and merge drop.md."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/e229d"
rows = None
for n in range(1, 14):
    r = subprocess.run(["/usr/bin/python3", str(ROOT / "scripts/e229_dropclash.py"), str(n)], capture_output=True, text=True)
    last = [x for x in r.stdout.splitlines() if x.startswith("|")]
    print(n, r.returncode, (last[-1][:140] if last else r.stderr[-200:]), flush=True)
    f = OUT / f"drop_{n}.md"
    if f.exists():
        ls = f.read_text().splitlines()
        rows = rows or ls[:2]
        rows.append(ls[2])
if rows:
    (OUT / "drop.md").write_text("\n".join(rows) + "\n")
