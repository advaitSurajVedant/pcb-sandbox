"""Check that every file under router/ at commit C matches the worktree copy byte for byte.
Usage: python3 runs/referee/check_router_pin.py <worktree> <commit>"""
import subprocess, sys
from pathlib import Path

wt, commit = Path(sys.argv[1]), sys.argv[2]
names = subprocess.run(["git", "-C", str(wt), "ls-tree", "-r", "--name-only", commit, "--", "router"],
                       capture_output=True, text=True, check=True).stdout.split()
bad = []
for n in names:
    blob = subprocess.run(["git", "-C", str(wt), "show", f"{commit}:{n}"], capture_output=True, check=True).stdout
    p = wt / n
    if not p.exists() or p.read_bytes() != blob:
        bad.append(n)
# files in worktree router/ not in commit (ignore caches)
extra = [str(p.relative_to(wt)) for p in (wt / "router").rglob("*")
         if p.is_file() and "__pycache__" not in p.parts and str(p.relative_to(wt)) not in names]
print({"files": len(names), "mismatch": bad, "extra": extra})
