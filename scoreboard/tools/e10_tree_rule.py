"""e10's tree rule (pcb-u6kj, the step after the owner set eval/VERSION = e10 in 6be720d5): the successor, under
evaluator e10, of e9's guard (scoreboard/tools/e9_tree_rule.py), same shape, no extra forms.

THE RULE. A run under e10 (dev-v2-rs2, place-v2-rs2) counts only from a tree whose eval/ passes this guard, and its
report names the guard (GUARD and the content file's sha256). The guard is written BY CONTENT, not by a commit hash:
every file under eval/ except eval/RELEASES must be in CONTENT_FILE with the same git blob id, and no file may be
missing or extra; eval/RELEASES must hold e10's record line (RELEASES_LINE). So a worktree at any commit, or the main
tree's working files, passes exactly when its eval/ bytes are e10's.

THE CONTENT (`fix`, once, in this step): git ls-tree of e10's release commit 6be720d5 under eval/, eval/RELEASES
left out. 6be720d5 is the owner's approval commit (eval/VERSION e10, comms/rfc/2026-10-20-e10-release.md); its eval/
differs from the referee's last eval/ commit only in eval/VERSION. It already holds h3's and pin34's files (the e9
guard's extra forms), so e10 has one form only. `fix` refuses unless the working tree's eval/ equals it.
CONTENT_SHA pins the written file; a new evaluator content is a new guard (or a new content file by RFC).

The hidden test keeps h3's scoring (300 s, no widths); its record carries the label e10 (the request's proposal (5)).

Usage: e10_tree_rule.py [REV]  (prints one JSON verdict; exit 1 when the tree does not pass)
       e10_tree_rule.py fix    (writes CONTENT_FILE from 6be720d5; prints its sha256)
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from e9_tree_rule import _diff, tree_map  # noqa: E402  (same readers: a rev or the working files)

ROOT = Path(__file__).resolve().parents[2]
GUARD = "scoreboard/tools/e10_tree_rule.py"
CONTENT_FILE = "scoreboard/tools/e10_tree_content.json"
CONTENT_SHA = "e3145d21765a225d0dba283f8600e038e518475ee83a4ec5202f04aa764ffa12"  # `fix` of 2026-10-21 (pcb-u6kj), 1552 files
RELEASE, RELEASE_COMMIT = "e10", "6be720d5c9bb09d1da2dfe4ab28040f06ed3cb23"
RELEASES_LINE = "e10 6be720d5c9bb09d1da2dfe4ab28040f06ed3cb23 6be720d5c9bb09d1da2dfe4ab28040f06ed3cb23 "
EXEMPT = ("eval/RELEASES",)
SHOW = 12  # list lengths in a verdict


def decide(tree: dict[str, str], releases: str, content: dict[str, str], git_ok: bool = True) -> dict:
    """The verdict on made-up or read inputs. content = {path: blob id} of e10 (RELEASES not in it). The tree passes
    exactly when its eval/ (RELEASES left out) equals content and RELEASES holds e10's line."""
    t = {p: b for p, b in tree.items() if p not in EXEMPT}
    missing, extra, wrong = _diff(t, content)
    hit = not (missing or extra or wrong)
    rel_ok = any(ln.startswith(RELEASES_LINE) for ln in releases.splitlines())
    ok = git_ok and bool(content) and hit and rel_ok
    return {"guard": GUARD, "release": RELEASE, "content_file": CONTENT_FILE, "content_sha256": CONTENT_SHA,
            "ok": ok, "content": "e10" if hit and content else None, "files": len(t), "content_files": len(content),
            "n_missing": len(missing), "n_extra": len(extra), "n_wrong": len(wrong), "missing": missing[:SHOW],
            "extra": extra[:SHOW], "wrong": wrong[:SHOW], "releases_has_e10_line": rel_ok, "git_ok": git_ok}


def content(root: Path = ROOT) -> dict[str, str]:
    """CONTENT_FILE's map, only when its sha256 is CONTENT_SHA ({} otherwise: never a pass)."""
    f = root / CONTENT_FILE
    if not CONTENT_SHA or not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != CONTENT_SHA:
        return {}
    return json.loads(f.read_text())["blobs"]


def read(root: Path = ROOT, rev: str | None = None) -> dict:
    tree, rel, ok = tree_map(root, rev)
    d = decide(tree, rel, content(root), ok)
    d["read"] = rev or "working files"
    return d


def only_e11_stage(root: Path = ROOT) -> bool:
    """pcb-nc4l step 3 (2026-10-21): True when the working files differ from e10's content only by e11's staged files
    (eval/tests/test_p1_release.py's E11_FILES and E11_READER_FILES at their pinned blobs, and that test file, which
    holds the pins) and eval/RELEASES still holds e10's line. e11 changes metrics.py, run_suite.py and e2e.py (the
    row's detail.structure only) and adds files: no table, compare or gain code moves, so stored e10 rows read the
    same here. It never makes a run count: the run's own tree must still hold e10's content (read(root, rev))."""
    import importlib

    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    p1 = importlib.import_module("eval.tests.test_p1_release")
    tree, rel, ok = tree_map(root, None)
    want = content(root)
    staged = {**getattr(p1, "E11_FILES", {}), **getattr(p1, "E11_READER_FILES", {})}
    if not ok or not want or not staged or not decide(tree, rel, want, ok).get("releases_has_e10_line"):
        return False
    t = {p: b for p, b in tree.items() if p not in EXEMPT}
    if [p for p in want if p not in t and p not in staged]:
        return False
    odd = [p for p, b in t.items() if want.get(p) != b and p != "eval/tests/test_p1_release.py" and staged.get(p) != b]
    return not odd and all(t.get(p) == b for p, b in staged.items())


def fix(root: Path = ROOT) -> dict:
    base, _, ok = tree_map(root, RELEASE_COMMIT)
    work, _, ok2 = tree_map(root, None)
    assert ok and ok2, "git failed"
    want = {p: b for p, b in base.items() if p not in EXEMPT}
    diff = sorted(p for p in set(want) | set(work) if p not in EXEMPT and want.get(p) != work.get(p))
    assert not diff, f"eval/ differs from {RELEASE_COMMIT[:7]} in {diff[:10]}"
    text = json.dumps({"release": RELEASE, "base": RELEASE_COMMIT, "files": len(want),
                       "blobs": dict(sorted(want.items()))}, indent=1)
    (root / CONTENT_FILE).write_text(text + "\n")
    return {"written": CONTENT_FILE, "sha256": hashlib.sha256((text + "\n").encode()).hexdigest(),
            "files": len(want)}


def main(argv: list[str]) -> int:
    if argv[:1] == ["fix"]:
        print(json.dumps(fix()))
        return 0
    d = read(ROOT, argv[0] if argv else None)
    print(json.dumps(d))
    return 0 if d["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
