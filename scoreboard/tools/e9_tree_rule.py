"""e9's tree rule (pcb-mrxc step 3; handoff 2026-10-15-pcb-mrxc-step2bii-part2.md, Next 2): the successor, under
evaluator e9, of e8's guard (scoreboard/tools/e8_tree_rule.py), same shape.

THE RULE. A run under e9 (dev-v2-rs, place-v2-rs) counts only from a tree whose eval/ passes this guard, and its
report names the guard (GUARD and the content file's sha256). The guard is written BY CONTENT, not by a commit hash:
every file under eval/ except eval/RELEASES must be in CONTENT_FILE with the same git blob id, and no file may be
missing or extra; eval/RELEASES must hold e9's record line (RELEASES_LINE). So a worktree at any commit, or the main
tree's working files, passes exactly when its eval/ bytes are e9's.

THE CONTENT (`fix`, once, in this step): git ls-tree of e9's release commit ab2f80c under eval/, eval/RELEASES left
out. ab2f80c is the human's approval commit (eval/VERSION e9); its eval/ differs from the referee's last eval/ commit
c6588b2 only in eval/VERSION. Unlike e8, nothing is added on top: every pinned file (test_p1_release.E9_FILES,
E9_READER_FILES, the rs suites) is already in that commit. `fix` refuses unless the working tree's eval/ equals it.
CONTENT_SHA pins the written file; a new evaluator content is a new guard (or a new content file by RFC).

The core takes a rev OR the working files: read(root, rev) with rev None = the bytes Python imports (tracked and
untracked, ignored files excluded, as test_p1_release counts them).

Usage: e9_tree_rule.py [REV]  (prints one JSON verdict; exit 1 when the tree does not pass)
       e9_tree_rule.py fix    (writes CONTENT_FILE from ab2f80c; prints its sha256)
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARD = "scoreboard/tools/e9_tree_rule.py"
CONTENT_FILE = "scoreboard/tools/e9_tree_content.json"
CONTENT_SHA = "d4f60031edb6ba42169b70c3203e37d6488e121876103041e6532d8befbe5b38"  # `fix` of 2026-10-15 (pcb-mrxc s3)
RELEASE, RELEASE_COMMIT = "e9", "ab2f80ca521905b32d5b0fe56da89702b8b6cd35"
RELEASES_LINE = "e9 ab2f80ca521905b32d5b0fe56da89702b8b6cd35 ab2f80ca521905b32d5b0fe56da89702b8b6cd35 "
EXEMPT = ("eval/RELEASES",)
SHOW = 12  # list lengths in a verdict


def _git(root: Path, *a: str, stdin: str | None = None) -> tuple[int, str]:
    r = subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, input=stdin)
    return r.returncode, r.stdout


def tree_map(root: Path = ROOT, rev: str | None = None) -> tuple[dict[str, str], str, bool]:
    """({eval/ path: blob id}, RELEASES text, git ok) of a commit (rev) or of the working files (rev None)."""
    if rev:
        rc, out = _git(root, "ls-tree", "-r", rev, "--", "eval")
        blobs = {ln.split("\t", 1)[1]: ln.split()[2] for ln in out.splitlines() if "\t" in ln}
        rc2, rel = _git(root, "show", f"{rev}:eval/RELEASES")
        return blobs, rel, rc == 0 and rc2 == 0
    rc, out = _git(root, "ls-files", "-co", "--exclude-standard", "--", "eval")
    paths = sorted({p for p in out.splitlines() if (root / p).is_file()})
    rc2, ids = _git(root, "hash-object", "--stdin-paths", stdin="\n".join(paths) + "\n")
    ids_l = ids.split()
    ok = rc == 0 and rc2 == 0 and len(ids_l) == len(paths)
    rel = (root / "eval/RELEASES").read_text() if (root / "eval/RELEASES").is_file() else ""
    return dict(zip(paths, ids_l)) if ok else {}, rel, ok


def decide(tree: dict[str, str], releases: str, content: dict[str, str], git_ok: bool = True) -> dict:
    """The verdict on made-up or read inputs. content = {path: blob id} of e9 (RELEASES not in it)."""
    t = {p: b for p, b in tree.items() if p not in EXEMPT}
    missing = sorted(p for p in content if p not in t)
    extra = sorted(p for p in t if p not in content)
    wrong = sorted(p for p in content if p in t and t[p] != content[p])
    rel_ok = any(ln.startswith(RELEASES_LINE) for ln in releases.splitlines())
    ok = git_ok and bool(content) and not missing and not extra and not wrong and rel_ok
    return {"guard": GUARD, "release": RELEASE, "content_file": CONTENT_FILE, "content_sha256": CONTENT_SHA,
            "ok": ok, "files": len(t), "content_files": len(content), "n_missing": len(missing),
            "n_extra": len(extra), "n_wrong": len(wrong), "missing": missing[:SHOW], "extra": extra[:SHOW],
            "wrong": wrong[:SHOW], "releases_has_e9_line": rel_ok, "git_ok": git_ok}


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
