"""E291 step 3: lane mm per stage on the srambo rerun with lane lock (informational)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "scripts/e289_s1a.py").read_text()
src = src.replace('E = ROOT / "runs/builder/e284/full"', 'E = ROOT / "runs/builder/e291/full"')
src = src.replace('out = {"karabas/gated": run("karabas", "gated"), "srambo/all": run("srambo", "all")}', 'out = {"srambo/all-rerun": run("srambo", "all")}')
src = src.replace("[:4]", "[:12]")
src = src.replace("s1a.json", "e291s3.json").replace("s1a.md", "e291s3.md")
src = src.replace("__file__", repr(str(ROOT / "scripts/e289_s1a.py")))
exec(compile(src, "e291s3", "exec"))
