"""Check that every file under router/ at commit C matches the worktree copy byte for byte.
Usage: python3 scoreboard/tools/check_router_pin.py <worktree> <commit>
Prints {'files': n, 'mismatch': [...], 'extra': [...]}; a pinned tree has both lists empty.
check(worktree, commit) returns the same dict (used by score_release.py)."""
import subprocess
import sys
from pathlib import Path


def check(wt, commit) -> dict:
    wt = Path(wt)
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
    return {"files": len(names), "mismatch": bad, "extra": extra}


if __name__ == "__main__":
    print(check(sys.argv[1], sys.argv[2]))
