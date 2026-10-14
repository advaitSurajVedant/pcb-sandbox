"""Option 6A of comms/rfc/2026-10-10-place-v1-release.md (accepted in 77c5561, the letter confirmed in f2afd0b): the
placement scorer p1 is released beside evaluator e6 and changes nothing that scores a routed board. Every file under
eval/ outside the placement set, PROTOCOL.md, README.md, RELEASES and VERSION has the bytes it had at e6's release
commit (compared by git blob id, the sha1 of the bytes), except the files evaluator e7 changed or added (E7_FILES;
comms/rfc/2026-10-11-pad-model-drill-offset.md, option A): those have exactly the bytes of e7's content, pinned here
by blob id, so the test still fails on any other edit under eval/. The comparison release g1
(comms/rfc/2026-10-11-promote-comparison-release.md) replaces two more files, pinned the same way
(G1_FILES). A later evaluator release changes this test in its own RFC; a later placement release may edit files
of PLACEMENT only."""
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
# The second placement suite place-v2 (eval/PROTOCOL.md section 11): its rule, its suite file and their test, added
# after p1. They are no part of scorer p1: PLACEMENT above is unchanged and stays pinned to p1's release commit.
PLACE_V2 = ("eval/make_place_v2.py", "eval/suites/place-v2.json", "eval/tests/test_place_v2.py")
P1_RELEASE = "c7abc45a1fc996faf9eb8cfd5c24bc9e874b158d"
EXEMPT = set(PLACEMENT) | set(DOCS) | set(publish.BOOKKEEPING) | set(HIDDEN) | set(PLACE_V2)
# Evaluator e7 = e6 + the pad model with a drill offset. Its files outside the placement set, by the git
# blob id of the release content (git hash-object); test_pad_offset.py is new, the others replace e6's.
E7_FILES = {
    "eval/canaries/expected.json": "b9fed054e8b20db2924d86b524dbef9fa0370f13",
    "eval/canaries/make.py": "29dcf4c1f7504bf66eac85a43e0bdff66be974b4",
    "eval/geom.py": "330c387cfdcc106f5fd877d94c93f15b5fda32d1",
    "eval/metrics.py": "911c8b63b24f7ad34e3903e3a1028387b8c546cc",
    "eval/tests/test_pad_offset.py": "26c7c064b149ddb59d4009bb2290c37e0617a2cc",
}
# Comparison release g1 = the promote comparison's clean-board half leaves out the boards that flip between the
# champion's rows. Two files, both replace e6's; neither scores a board.
G1_FILES = {
    "eval/compare.py": "c6d013aa1b2e756aef860695929d7569eddcc813",
    "eval/tests/test_compare.py": "cc90e253e5b21d980ccc17834ea0f2fd98f08b82",
}
# Evaluator e8 = e7 + the track-width limit from the designer's board and the neck check (eval/PROTOCOL.md
# section 12). Its files outside the placement set, by blob id: three replace e7's, two are new.
E8_FILES = {
    "eval/canaries/expected.json": "2752a7815431df86425ea141209e7d257d3d7de9",
    "eval/canaries/make.py": "5d2b3c72ab1366566d588ea77f4bf6baaeca3231",
    "eval/metrics.py": "e74ac5ddfd412f6bd91600de67883dea954656fe",
    "eval/tests/test_widths.py": "a3bfa4ec9ee978183e5da6e4f5ec415afbf7d739",
    "eval/widths.py": "0dc04bfb303b96b8953bdb0fd5a28b8ff12684b6",
}


def _git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def _blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def test_everything_outside_the_placement_set_is_e6_or_e7s_pinned_content():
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
    # e7's files are pinned to its content: each really differs from e6's bytes, and one is new
    assert not [p for p in E7_FILES if p in EXEMPT or then.get(p) == E7_FILES[p]]
    assert [p for p in E7_FILES if p not in then] == ["eval/tests/test_pad_offset.py"]
    # g1's two files replace e6's bytes: none is exempt, new or one of e7's
    assert not [p for p in G1_FILES if p in EXEMPT or p in E7_FILES or then.get(p) in (None, G1_FILES[p])]
    # e8's five files: none is exempt or one of g1's; three replace e7's content, two are new
    assert not [p for p in E8_FILES if p in EXEMPT or p in G1_FILES or then.get(p) == E8_FILES[p]]
    assert sorted(p for p in E8_FILES if p not in then) == ["eval/tests/test_widths.py", "eval/widths.py"]
    assert sorted(p for p in E8_FILES if p in E7_FILES and E8_FILES[p] != E7_FILES[p]) == [
        "eval/canaries/expected.json", "eval/canaries/make.py", "eval/metrics.py"]
    want = then | E7_FILES | G1_FILES | E8_FILES
    changed = sorted(p for p in now if p not in EXEMPT and (
        p not in want or not (ROOT / p).is_file() or _blob_id((ROOT / p).read_bytes()) != want[p]))
    gone = sorted(p for p in want if p not in EXEMPT and p not in now)
    assert not changed, f"not e6's bytes (cce1b7c) and not e7's or g1's pinned content: {changed[:10]}"
    assert not gone, f"in e6's eval/ or in e7's list and no longer here: {gone[:10]}"
    assert len([p for p in now if p not in EXEMPT]) == len([p for p in want if p not in EXEMPT])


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
