"""Option 6A of comms/rfc/2026-10-10-place-v1-release.md (accepted in 77c5561, the letter confirmed in f2afd0b): the
placement scorer p1 is released beside evaluator e6 and changes nothing that scores a routed board. Every file under
eval/ outside the placement set, PROTOCOL.md, README.md, RELEASES and VERSION has the bytes it had at e6's release
commit (compared by git blob id, the sha1 of the bytes). A later evaluator release changes this test in its own RFC;
a later placement release may edit files of PLACEMENT only."""
from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

from eval.baselines import publish

ROOT = Path(__file__).resolve().parents[2]
E6_RELEASE = "cce1b7cd7646cd12916b5f73ea33da4d79d507c1"
PLACEMENT = (  # the placement set, by name: what scorer p1 is made of (eval/PROTOCOL.md section 11)
    "eval/e2e.py", "eval/e2e_kinds.py", "eval/grid_pack.py", "eval/make_place_v1.py", "eval/place_suite.py",
    "eval/place_v1_make_input.py", "eval/placement.py", "eval/suites/place-v1.json",
    "eval/tests/p0_fixtures.py", "eval/tests/test_e2e.py", "eval/tests/test_e2e_kinds.py",
    "eval/tests/test_grid_pack.py", "eval/tests/test_p1_release.py", "eval/tests/test_place_v1.py",
    "eval/tests/test_placement.py",
)
DOCS = ("eval/PROTOCOL.md", "eval/README.md")
# The hidden test's placement path (eval/PROTOCOL.md section 10): a runner and its test, added after p1.
# It calls p1's and the hidden test's functions and holds no scoring code of its own.
HIDDEN = ("eval/holdout_place.py", "eval/tests/test_holdout_place.py")
P1_RELEASE = "c7abc45a1fc996faf9eb8cfd5c24bc9e874b158d"
EXEMPT = set(PLACEMENT) | set(DOCS) | set(publish.BOOKKEEPING) | set(HIDDEN)


def _git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def _blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def test_everything_outside_the_placement_set_is_e6():
    assert publish.release_commit("e6", ROOT) == E6_RELEASE  # the e6 line of eval/RELEASES is found as before
    then: dict[str, str] = {}
    for entry in _git("ls-tree", "-r", "-z", E6_RELEASE, "--", "eval").split(b"\0"):
        if entry:
            head, path = entry.split(b"\t", 1)
            then[path.decode()] = head.split()[2].decode()
    assert "eval/metrics.py" in then and "eval/run_suite.py" in then  # the listing is e6's eval/ tree
    # tracked files and untracked ones that .gitignore does not cover: a new file under eval/ is seen too
    now = [p.decode() for p in
           _git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "eval").split(b"\0") if p]
    assert len(set(PLACEMENT)) == 15
    assert not sorted(p for p in PLACEMENT + DOCS + publish.BOOKKEEPING if p not in now)
    changed = sorted(p for p in now if p not in EXEMPT and (
        p not in then or not (ROOT / p).is_file() or _blob_id((ROOT / p).read_bytes()) != then[p]))
    gone = sorted(p for p in then if p not in EXEMPT and p not in now)
    assert not changed, f"not e6's bytes (cce1b7c): {changed[:10]}"
    assert not gone, f"in e6's eval/ and no longer here: {gone[:10]}"
    assert len([p for p in now if p not in EXEMPT]) == len([p for p in then if p not in EXEMPT])


def test_the_hidden_test_path_leaves_p1_as_released():
    """Every file of the placement set except this test has the bytes of p1's release commit: a p1 row
    scored before the hidden-test path was added is scored by the same code after it."""
    assert publish.release_commit("p1", ROOT) == P1_RELEASE
    then = {}
    for entry in _git("ls-tree", "-r", "-z", P1_RELEASE, "--", "eval").split(b"\0"):
        if entry:
            head, path = entry.split(b"\t", 1)
            then[path.decode()] = head.split()[2].decode()
    changed = sorted(p for p in PLACEMENT if p != "eval/tests/test_p1_release.py"
                     and _blob_id((ROOT / p).read_bytes()) != then.get(p))
    assert not changed, f"not p1's bytes (c7abc45): {changed}"
    assert all((ROOT / p).is_file() for p in HIDDEN) and not set(HIDDEN) & set(then)
