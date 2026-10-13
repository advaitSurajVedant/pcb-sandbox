"""e7's promote comparison, as released: eval/compare.py at e7's release commit fdd5eef, read from git and loaded
from a file by path. For the tools and tests whose published results are records of e7's comparison: they must not
follow the live eval/ tree into a later release of the comparison (pcb-sy38 step 0, 2026-10-13; the Referee's ruling
runs/referee/pcb-sy38/ruling-r7.md, its content pre-ruled by the lead at PLAN c20261013-053427). The released file
imports the standard library only, so it needs nothing of eval/ beside it. No copy of the file is kept under
scoreboard/: git is the source, and the bytes git gives must have the pinned blob id.

    mod = load()        # mod.decide(...), mod._SAME, ...: exactly as at fdd5eef, whatever eval/ holds today
"""
from __future__ import annotations

import hashlib
import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RELEASE, RELEASE_COMMIT, PATH = "e7", "fdd5eef", "eval/compare.py"
BLOB = "862a345975ba8ca01c37fc1f9381cca435272440"
NAME = "_e7_compare_at_fdd5eef"  # the module's own name: never "eval.compare"


def blob_id(data: bytes) -> str:
    """git's blob id of these bytes."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def source(root: Path = ROOT) -> bytes:
    """The released file's bytes from the repository at root. Anything but the pinned blob stops."""
    r = subprocess.run(["git", "show", f"{RELEASE_COMMIT}:{PATH}"], cwd=root, capture_output=True)
    if r.returncode != 0:
        why = r.stderr.decode(errors="replace").strip()[:120]
        raise RuntimeError(f"git gives no {RELEASE_COMMIT}:{PATH} in {root}: {why}")
    if blob_id(r.stdout) != BLOB:
        raise RuntimeError(f"{RELEASE_COMMIT}:{PATH} has blob id {blob_id(r.stdout)}, the pinned one is {BLOB}")
    return r.stdout


def load(root: Path = ROOT):
    """e7's comparison as a module under its own name: one a process, never the tree's eval.compare."""
    if NAME in sys.modules:
        return sys.modules[NAME]
    data = source(root)
    with tempfile.TemporaryDirectory(prefix="e7-compare-") as d:
        f = Path(d) / "compare.py"
        f.write_bytes(data)
        spec = importlib.util.spec_from_file_location(NAME, f)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[NAME] = mod  # dataclasses look their module up by name while the file runs
        try:
            spec.loader.exec_module(mod)
        except BaseException:
            sys.modules.pop(NAME, None)
            raise
    mod.E7_SOURCE = {"release": RELEASE, "commit": RELEASE_COMMIT, "path": PATH, "blob": BLOB}
    return mod
