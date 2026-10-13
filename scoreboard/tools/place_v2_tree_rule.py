"""Tree rule for place-v2 runs since release h2 (pcb-47ma, 2026-10-12). The rule's text and its check, in one place.

Before h2 the rule read: a place-v2 run counts from a tree whose eval/ equals 9bf28c5's but for eval/RELEASES.
Release h2 (d12108c, the hidden-test path's stand-in for uv) changed three files under eval/ in the main tree, none
of which the suite runner loads. RULE below is the Referee's ruling; `decide` is the check every tool uses
(runs/referee/placement-v4-place-v2/rec.py at each wave, scoreboard/tools/noise_place_v2_e7.py at --check).

Release g1 (4507179, the corrected promote comparison; pcb-sy38, 2026-10-13) changed four files under eval/, one of
which (eval/compare.py) the suite runner can load. RULE stays byte for byte; RULE_G1 beside it is the amendment. It
carries a reading only while its sha256 is the one fixed in G1_HASH_FILE (step `fix-g1`, run once, before any stored
head was read with it). A tree that names none of g1's three new files is read exactly as before.

usage: uv run python scoreboard/tools/place_v2_tree_rule.py [REV]     one JSON line; exit 1 = the tree does not count
       uv run python scoreboard/tools/place_v2_tree_rule.py fix-g1    RULE_G1's hash, written once; reads no tree
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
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
# Amendment for release g1 (pcb-sy38 step 2, 2026-10-13; ruling runs/referee/pcb-sy38/ruling-step2.md sections 4 and 7,
# older than this edit). RULE above stays byte for byte; the amendment has its own hash in G1_HASH_FILE.
G1 = "4507179"
G1_NEW = ("eval/compare.py", "eval/tests/test_compare.py", "eval/tests/test_p1_release.py")
G1_FILES = (*G1_NEW, "eval/PROTOCOL.md")
G1_HASH_FILE = "runs/referee/pcb-sy38/tree-rule-g1.json"
RULE_G1 = (
    "AMENDMENT FOR RELEASE g1 (pcb-sy38, 2026-10-13; the Referee's ruling runs/referee/pcb-sy38/ruling-step2.md, "
    "within the lead's rulings of PLAN c20261013-071927). The rule above stays as it is for every tree in which `git "
    "diff --name-only 9bf28c5 <tree> -- eval` names none of eval/compare.py, eval/tests/test_compare.py and "
    "eval/tests/test_p1_release.py: such a tree is read as before, with the same fields. A tree that names any of "
    "those three counts when (a) `git status --porcelain -- eval` is empty, (b) every path named is eval/RELEASES, "
    "one of those three or one of release h2's three files, (c) all four files of release g1 (those three and "
    "eval/PROTOCOL.md) have the blob ids they have at 4507179, g1's release commit, read from git, (d) each of h2's "
    "other two files (eval/holdout_place.py, eval/tests/test_holdout_place.py) that is named has the blob id it has "
    "at d12108c, and (e) the sha256 of this text is the one fixed in runs/referee/pcb-sy38/tree-rule-g1.json before "
    "any stored head was read with it. So eval/PROTOCOL.md with 4507179's blob id counts only in a tree with all "
    "four of g1's files at 4507179's ids; in any other tree it must be 9bf28c5's or d12108c's as before. Why: "
    "eval/compare.py IS one of the 23 files eval.place_suite can load (through eval/run_suite.py), so in a g1 tree "
    "the loadable bytes are no longer all 9bf28c5's: that one file is g1's. Release g1 changed its docstring, added "
    "GATE and changed decide(); the files eval.place_suite can load use compare.aggregate only, and aggregate() has "
    "the same source at 9bf28c5 and at 4507179 (runs/referee/pcb-sy38/discover.json). So a run's rows (P0 and T0 to "
    "T5 of each board) come from the same code; g1 changes the promote comparison, which reads rows after a run. "
    "g1's other three files are a document and two test files, which no run loads. Not covered, as before: dev-v2, "
    "dev-v1 and place-v1 runs.")
HEX = re.compile(r"^[0-9a-f]{40}$")


def g1_rule_sha() -> str:
    return hashlib.sha256(RULE_G1.encode()).hexdigest()


def g1_fixed_sha(path=None) -> str:
    """The sha256 the hash file holds; "" when no file there can be read. path None = G1_HASH_FILE of this tree (a
    test hands in its own file: the real one is written by `fix-g1` only)."""
    p = Path(path) if path is not None else ROOT / G1_HASH_FILE
    try:
        return str(json.loads(p.read_text()).get("sha256") or "")
    except (OSError, ValueError, AttributeError):
        return ""


def _not_at(n: str, at_tree: dict, want: dict) -> bool:
    return not HEX.match(str(at_tree.get(n) or "")) or at_tree.get(n) != want.get(n)


def decide(names, at_tree: dict, at_h2: dict, status: str = "", at_g1: dict | None = None, g1_fixed: str = "") -> dict:
    """names = paths git names as different from 9bf28c5 under eval/; at_tree / at_h2 = blob id of each h2 file in
    the tree and at d12108c; status = `git status --porcelain -- eval`. A blob id git did not give counts as wrong.
    RULE_G1: when names holds one of G1_NEW, at_tree must also give g1's files, at_g1 = their blob ids at 4507179 and
    g1_fixed = the sha256 the hash file holds. A tree that names none of G1_NEW gets h2's keys and values, no more."""
    names = sorted(set(names))
    clean = status == ""
    if not any(n in G1_NEW for n in names):  # RULE alone, as before g1
        outside = [n for n in names if n != BOOK and n not in H2_FILES]
        named = [n for n in names if n in H2_FILES]
        wrong = [n for n in named if _not_at(n, at_tree, at_h2)]
        return {"ok": clean and not outside and not wrong, "as_released": clean and not outside and not named,
                "outside_rule": outside, "h2_files_named": named, "h2_files_not_at_d12108c": wrong,
                "status_porcelain_eval": status, "diff_names": names}
    at_g1 = at_g1 or {}
    outside = [n for n in names if n != BOOK and n not in H2_FILES and n not in G1_NEW]
    named = [n for n in names if n in H2_FILES]
    wrong = [n for n in named if n not in G1_FILES and _not_at(n, at_tree, at_h2)]  # PROTOCOL.md: by g1's id below
    g1_wrong = [n for n in G1_FILES if _not_at(n, at_tree, at_g1)]
    fixed = g1_fixed == g1_rule_sha()
    return {"ok": clean and not outside and not wrong and not g1_wrong and fixed, "as_released": False,
            "outside_rule": outside, "h2_files_named": named, "h2_files_not_at_d12108c": wrong,
            "status_porcelain_eval": status, "diff_names": names,
            "g1_files_named": [n for n in names if n in G1_FILES], "g1_files_not_at_4507179": g1_wrong,
            "g1_rule": {"sha256": g1_rule_sha(), "fixed": fixed, "file": G1_HASH_FILE}, "g1_release": G1}


def read(rev: str = "HEAD", status: str | None = None, g1_file=None) -> dict:
    """The rule on commit `rev` of this repository; status None = read the working tree's (pass "" for a commit that
    is not checked out). A git failure on the diff or the status raises: it never reads as a pass. g1_file = the
    hash file of RULE_G1 (None = this tree's G1_HASH_FILE)."""
    def git(*a, check=True):
        r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=check)
        return r.stdout.strip() if r.returncode == 0 else ""
    names = git("diff", "--name-only", REL, rev, "--", "eval").split()
    if status is None:
        status = git("status", "--porcelain", "--", "eval")
    d = decide(names, {n: git("rev-parse", f"{rev}:{n}", check=False) for n in (*H2_FILES, *G1_NEW)},
               {n: git("rev-parse", f"{H2}:{n}", check=False) for n in H2_FILES}, status,
               {n: git("rev-parse", f"{G1}:{n}", check=False) for n in G1_FILES}, g1_fixed_sha(g1_file))
    d.update({"rev": rev, "suite_release": REL, "h2_release": H2})
    return d


def fix_g1() -> int:
    """RULE_G1's hash, written once (never overwritten); reads no tree and no record."""
    p = ROOT / G1_HASH_FILE
    if p.exists():
        same = g1_fixed_sha(p) == g1_rule_sha()
        print(json.dumps({"rule_g1": "already written", "same_text": same}))
        return 0 if same else 2
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"sha256": g1_rule_sha(), "written": time.strftime("%Y-%m-%d %H:%M:%S"),
                             "amends": "the place-v2 tree rule (RULE stays byte for byte)",
                             "rule_sha256": hashlib.sha256(RULE.encode()).hexdigest(), "text": RULE_G1}, indent=1) + "\n")
    print(json.dumps({"rule_g1": "written", "sha256": g1_rule_sha()[:16], "file": G1_HASH_FILE}))
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["fix-g1"]:
        sys.exit(fix_g1())
    out = read(sys.argv[1] if len(sys.argv) > 1 else "HEAD")
    print(json.dumps(out))
    sys.exit(0 if out["ok"] else 1)
