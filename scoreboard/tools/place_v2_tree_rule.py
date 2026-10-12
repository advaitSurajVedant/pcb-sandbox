"""Tree rule for place-v2 runs since release h2 (pcb-47ma, 2026-10-12). The rule's text and its check, in one place.

Before h2 the rule read: a place-v2 run counts from a tree whose eval/ equals 9bf28c5's but for eval/RELEASES.
Release h2 (d12108c, the hidden-test path's stand-in for uv) changed three files under eval/ in the main tree, none
of which the suite runner loads. RULE below is the Referee's ruling; `decide` is the check every tool uses
(runs/referee/placement-v4-place-v2/rec.py at each wave, scoreboard/tools/noise_place_v2_e7.py at --check).

usage: uv run python scoreboard/tools/place_v2_tree_rule.py [REV]     one JSON line; exit 1 = the tree does not count
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REL, H2, BOOK = "9bf28c5", "d12108c", "eval/RELEASES"
H2_FILES = ("eval/PROTOCOL.md", "eval/holdout_place.py", "eval/tests/test_holdout_place.py")
RULE = (
    "A place-v2 run counts from a tree when (a) `git status --porcelain -- eval` is empty, (b) every path that "
    "`git diff --name-only 9bf28c5 <tree> -- eval` names is eval/RELEASES or one of release h2's three files "
    "(eval/PROTOCOL.md, eval/holdout_place.py, eval/tests/test_holdout_place.py), and (c) each of those three that "
    "is named has the blob id it has at d12108c, h2's release commit. Why: the files eval.place_suite can load (23 "
    "by static import closure, 19 of them under eval/; runs/referee/h2-record/closure.py and closure.json) hold none "
    "of the three and are 9bf28c5's byte for byte, so the scoring bytes are the released ones. A tree as released "
    "(no h2 file named) still counts. Not covered: dev-v2, dev-v1 and place-v1 runs, which need a tree whose eval/ "
    "is fdd5eef's.")
HEX = re.compile(r"^[0-9a-f]{40}$")


def decide(names, at_tree: dict, at_h2: dict, status: str = "") -> dict:
    """names = paths git names as different from 9bf28c5 under eval/; at_tree / at_h2 = blob id of each h2 file in
    the tree and at d12108c; status = `git status --porcelain -- eval`. A blob id git did not give counts as wrong."""
    names = sorted(set(names))
    outside = [n for n in names if n != BOOK and n not in H2_FILES]
    named = [n for n in names if n in H2_FILES]
    wrong = [n for n in named if not HEX.match(str(at_tree.get(n) or "")) or at_tree.get(n) != at_h2.get(n)]
    clean = status == ""
    return {"ok": clean and not outside and not wrong, "as_released": clean and not outside and not named,
            "outside_rule": outside, "h2_files_named": named, "h2_files_not_at_d12108c": wrong,
            "status_porcelain_eval": status, "diff_names": names}


def read(rev: str = "HEAD", status: str | None = None) -> dict:
    """The rule on commit `rev` of this repository; status None = read the working tree's (pass "" for a commit that
    is not checked out). A git failure on the diff or the status raises: it never reads as a pass."""
    def git(*a, check=True):
        r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=check)
        return r.stdout.strip() if r.returncode == 0 else ""
    names = git("diff", "--name-only", REL, rev, "--", "eval").split()
    if status is None:
        status = git("status", "--porcelain", "--", "eval")
    d = decide(names, {n: git("rev-parse", f"{rev}:{n}", check=False) for n in H2_FILES},
               {n: git("rev-parse", f"{H2}:{n}", check=False) for n in H2_FILES}, status)
    d.update({"rev": rev, "suite_release": REL, "h2_release": H2})
    return d


if __name__ == "__main__":
    out = read(sys.argv[1] if len(sys.argv) > 1 else "HEAD")
    print(json.dumps(out))
    sys.exit(0 if out["ok"] else 1)
