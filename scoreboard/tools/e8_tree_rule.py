"""e8's tree rule (pcb-n0h7 S6b, S6.6; PLAN c20261014-143736; REVIEW c20261014-135129 R12 (a) and R13): the
successor, under evaluator e8, of e7's three tree rules (R7 of decide_place_v1_e7.py, place_v2_tree_rule.py, and
"dev runs count only from a worktree at fdd5eef").

THE RULE. A run under e8 (dev-v2, dev-v1, place-v1, place-v2, and their w1 successors) counts only from a tree whose
eval/ passes this guard, and its report names the guard (GUARD and the content file's sha256). The guard is written
BY CONTENT, not by a commit hash: every file under eval/ except eval/RELEASES must be in CONTENT_FILE with the same
git blob id, and no file may be missing or extra; eval/RELEASES must hold e8's record line (RELEASES_LINE). So a
worktree at any commit, or the main tree's working files, passes exactly when its eval/ bytes are e8's.

THE CONTENT (`fix`, once, in this step): git ls-tree of e8's release commit e4b1e49 under eval/ (93 files, the
release's bytes) with these replaced or added, each by the blob id the working tree holds and pinned elsewhere:
the 346 w1 files (eval/suites/w1/, S5; pinned by test_p1_release.W1_MANIFESTS and the manifests' sha256), the 5
reader files of S6a and S6b (test_p1_release.E8_READER_FILES, two of them remade by S7a), the 4 hidden-test files
of S7a (test_p1_release.E8_HIDDEN_FILES), and eval/tests/test_p1_release.py itself. `fix`
refuses unless that map equals the working tree's map, i.e. eval/ differs from e4b1e49 only in those files.
CONTENT_SHA pins the written file; a new evaluator content is a new guard (or a new content file by RFC).

The core takes a rev OR the working files: read(root, rev) with rev None = the bytes Python imports (tracked and
untracked, ignored files excluded, as test_p1_release counts them).

Usage: e8_tree_rule.py [REV]  (prints one JSON verdict; exit 1 when the tree does not pass)
       e8_tree_rule.py fix    (writes CONTENT_FILE from e4b1e49 + the pins; prints its sha256)
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUARD = "scoreboard/tools/e8_tree_rule.py"
CONTENT_FILE = "scoreboard/tools/e8_tree_content.json"
CONTENT_SHA = "899ae1b911b6905fe8a0de7480dedb643d877a472d192e905ed2bacea99ebc47"  # `fix` of 2026-10-14 (S7a)
RELEASE, RELEASE_COMMIT = "e8", "e4b1e49590ac4b7b12387439ea64fef6b54d0b33"
RELEASES_LINE = "e8 e4b1e49590ac4b7b12387439ea64fef6b54d0b33 3410aa708a19605d8a5b7889e0eb729b44c349f4 "
EXEMPT = ("eval/RELEASES",)
W1_DIR = "eval/suites/w1/"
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
    """The verdict on made-up or read inputs. content = {path: blob id} of e8 (RELEASES not in it)."""
    t = {p: b for p, b in tree.items() if p not in EXEMPT}
    missing = sorted(p for p in content if p not in t)
    extra = sorted(p for p in t if p not in content)
    wrong = sorted(p for p in content if p in t and t[p] != content[p])
    rel_ok = any(ln.startswith(RELEASES_LINE) for ln in releases.splitlines())
    ok = git_ok and bool(content) and not missing and not extra and not wrong and rel_ok
    return {"guard": GUARD, "release": RELEASE, "content_file": CONTENT_FILE, "content_sha256": CONTENT_SHA,
            "ok": ok, "files": len(t), "content_files": len(content), "n_missing": len(missing),
            "n_extra": len(extra), "n_wrong": len(wrong), "missing": missing[:SHOW], "extra": extra[:SHOW],
            "wrong": wrong[:SHOW], "releases_has_e8_line": rel_ok, "git_ok": git_ok}


def content(root: Path = ROOT) -> dict[str, str]:
    """CONTENT_FILE's map, only when its sha256 is CONTENT_SHA ({} otherwise: never a pass)."""
    f = root / CONTENT_FILE
    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != CONTENT_SHA:
        return {}
    return json.loads(f.read_text())["blobs"]


def read(root: Path = ROOT, rev: str | None = None) -> dict:
    tree, rel, ok = tree_map(root, rev)
    d = decide(tree, rel, content(root), ok)
    d["read"] = rev or "working files"
    return d


def fix(root: Path = ROOT) -> dict:
    sys.path.insert(0, str(root))
    from eval.tests import test_p1_release as P  # the pins the release test holds
    base, _, ok = tree_map(root, RELEASE_COMMIT)
    work, _, ok2 = tree_map(root, None)
    assert ok and ok2, "git failed"
    want = {p: b for p, b in base.items() if p not in EXEMPT}
    want.update({p: b for p, b in work.items() if p.startswith(W1_DIR)})
    want.update(P.E8_READER_FILES)
    want.update(P.E8_HIDDEN_FILES)  # S7a (REVIEW c20261014-145507 R19, R22, R24): the hidden-test plumbing
    want["eval/tests/test_p1_release.py"] = work["eval/tests/test_p1_release.py"]
    diff = sorted(p for p in set(want) | set(work) if p not in EXEMPT and want.get(p) != work.get(p))
    assert not diff, f"eval/ differs from e4b1e49 + the pins in {diff[:10]}"
    n_w1 = sum(p.startswith(W1_DIR) for p in want)
    assert n_w1 == 346, n_w1
    text = json.dumps({"release": RELEASE, "base": RELEASE_COMMIT, "w1_files": n_w1,
                       "reader_files": sorted(P.E8_READER_FILES), "hidden_files": sorted(P.E8_HIDDEN_FILES),
                       "blobs": dict(sorted(want.items()))}, indent=1)
    (root / CONTENT_FILE).write_text(text + "\n")
    return {"written": CONTENT_FILE, "sha256": hashlib.sha256((text + "\n").encode()).hexdigest(),
            "files": len(want), "w1_files": n_w1}


def main(argv: list[str]) -> int:
    if argv[:1] == ["fix"]:
        print(json.dumps(fix()))
        return 0
    d = read(ROOT, argv[0] if argv else None)
    print(json.dumps(d))
    return 0 if d["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
