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

H3 (pcb-981x; the lead's ruling, REVIEW c20261015-162940): the hidden-test-only release h3 (the human's answer A to
comms/rfc/2026-10-15-holdout-clean-rule.md) changes exactly the four files of H3, none of which a suite run imports
(eval/holdout.py is read only by the hidden runners and tests). A tree also passes when its eval/ is e9's content
with EXACTLY those four files at their h3 blobs ("content": "e9+h3"); a tree with only some of them at h3, or any
other file changed, fails. CONTENT_FILE stays e9's record, unchanged.

PIN34 (pcb-it1r; the lead's ruling option b, REVIEW c20261016-164638; program.md Promotion, approved 2026-10-16): the
pin release pin34 adds eval.place_suite --pin-spec (an opt-in inner-router pin; the default stays v21). On top of the
h3 form it changes exactly the four files of PIN34 (PROTOCOL.md and test_p1_release.py again, place_suite.py, and the
new test eval/tests/test_place_pin_spec.py). A tree also passes as "e9+h3+pin34" when its eval/ is the h3 form with
EXACTLY those four files at their pin34 blobs; a partial set, or any other change, fails. Scorer files are untouched.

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
H3 = {  # release h3's files at their h3 blobs (pcb-981x); their e9 blobs are CONTENT_FILE's
    "eval/PROTOCOL.md": "653e3ef22071aefbbb8f59d931c09213e7b80361",
    "eval/holdout.py": "8ffa7a0764bca240435c91725a7acf6d6b972650",
    "eval/tests/test_holdout.py": "f1ecea082b5870643f6780c20a1b745fafd19102",
    "eval/tests/test_p1_release.py": "190e76be2210030749dc875bc1a8f9dc9d20c547",
}
PIN34 = {  # pin release pin34's files at their pin34 blobs (pcb-it1r); applied on top of H3
    "eval/PROTOCOL.md": "770cc402a47e5d6a4ec1c8efc13fc31ae3fe6d14",
    "eval/place_suite.py": "5b5589cddf000cf36ad902baa0ab23cbed12553e",
    "eval/tests/test_p1_release.py": "0b66da6ce4dbef36368cb76c7efd54e04dc1e7d7",
    "eval/tests/test_place_pin_spec.py": "a97515427967f08edf2948e2394acd15db914e31",
}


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


def _diff(t: dict[str, str], want: dict[str, str]) -> tuple[list[str], list[str], list[str]]:
    missing = sorted(p for p in want if p not in t)
    extra = sorted(p for p in t if p not in want)
    wrong = sorted(p for p in want if p in t and t[p] != want[p])
    return missing, extra, wrong


def decide(tree: dict[str, str], releases: str, content: dict[str, str], git_ok: bool = True,
           h3: dict[str, str] | None = None, pin34: dict[str, str] | None = None) -> dict:
    """The verdict on made-up or read inputs. content = {path: blob id} of e9 (RELEASES not in it); h3 = H3 unless
    given, pin34 = PIN34 unless given. The tree passes as "e9" (content exactly), as "e9+h3" (content with every h3
    path at its h3 blob) or as "e9+h3+pin34" (the h3 form with every pin34 path at its pin34 blob); the h3 and pin34
    forms exist only when every h3 path is in content. A failing tree is reported against e9's content."""
    h3 = H3 if h3 is None else h3
    pin34 = PIN34 if pin34 is None else pin34
    t = {p: b for p, b in tree.items() if p not in EXEMPT}
    forms = [("e9", content)]
    if content and h3 and all(p in content for p in h3):
        forms.append(("e9+h3", {**content, **h3}))
        if pin34:  # pin34 exists only on top of the h3 form
            forms.append(("e9+h3+pin34", {**content, **h3, **pin34}))
    diffs = [(name, _diff(t, want)) for name, want in forms]
    hit = [(name, d) for name, d in diffs if not any(d)]
    name, (missing, extra, wrong) = hit[0] if hit else diffs[0]
    rel_ok = any(ln.startswith(RELEASES_LINE) for ln in releases.splitlines())
    ok = git_ok and bool(content) and bool(hit) and rel_ok
    return {"guard": GUARD, "release": RELEASE, "content_file": CONTENT_FILE, "content_sha256": CONTENT_SHA,
            "ok": ok, "content": name if hit else None, "files": len(t), "content_files": len(content),
            "n_missing": len(missing), "n_extra": len(extra), "n_wrong": len(wrong), "missing": missing[:SHOW],
            "extra": extra[:SHOW], "wrong": wrong[:SHOW], "releases_has_e9_line": rel_ok, "git_ok": git_ok}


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
