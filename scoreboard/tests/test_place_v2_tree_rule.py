"""The place-v2 tree rule since release h2 (scoreboard/tools/place_v2_tree_rule.py): each way it must fail, and the
three fixed commits it was written for. No test reads HEAD: a later release must not break these."""
import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_s = importlib.util.spec_from_file_location("place_v2_tree_rule", ROOT / "scoreboard/tools/place_v2_tree_rule.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)

A, B = "a" * 40, "b" * 40
SAME = {n: A for n in M.H2_FILES}


def test_as_released_counts():
    for names in ([], [M.BOOK]):
        d = M.decide(names, SAME, SAME)
        assert d["ok"] and d["as_released"] and not d["h2_files_named"]


def test_h2_files_at_their_release_blobs_count():
    d = M.decide([M.BOOK, *M.H2_FILES], SAME, SAME)
    assert d["ok"] and not d["as_released"] and d["h2_files_named"] == sorted(M.H2_FILES)
    one = M.decide([M.H2_FILES[1]], SAME, SAME)
    assert one["ok"] and not one["as_released"]


def test_an_h2_file_with_another_blob_does_not_count():
    for n in M.H2_FILES:
        d = M.decide(list(M.H2_FILES), {**SAME, n: B}, SAME)
        assert not d["ok"] and d["h2_files_not_at_d12108c"] == [n]


def test_a_blob_git_did_not_give_does_not_count():
    none = {n: "" for n in M.H2_FILES}
    assert not M.decide(list(M.H2_FILES), none, none)["ok"]
    assert not M.decide([M.H2_FILES[0]], {}, {})["ok"]


def test_any_other_eval_file_does_not_count():
    for other in ("eval/metrics.py", "eval/place_suite.py", "eval/VERSION", "eval/suites/place-v2.json"):
        d = M.decide([M.BOOK, *M.H2_FILES, other], SAME, SAME)
        assert not d["ok"] and not d["as_released"] and d["outside_rule"] == [other]


def test_a_dirty_eval_does_not_count():
    d = M.decide([], SAME, SAME, " M eval/metrics.py")
    assert not d["ok"] and not d["as_released"]


def test_fixed_commits():
    if subprocess.run(["git", "rev-parse", "-q", "--verify", "d12108c^{commit}"], cwd=ROOT,
                      capture_output=True).returncode != 0:
        pytest.skip("no git history here")
    rel = M.read("9bf28c5", status="")
    assert rel["ok"] and rel["as_released"] and rel["diff_names"] == []
    h2 = M.read("d12108c", status="")
    assert h2["ok"] and not h2["as_released"] and h2["h2_files_named"] == sorted(M.H2_FILES)
    assert set(h2["diff_names"]) <= {M.BOOK, *M.H2_FILES}
    e7 = M.read("fdd5eef", status="")     # the e7 release: place-v2's own files are missing there
    assert not e7["ok"] and e7["outside_rule"]
    with pytest.raises(subprocess.CalledProcessError):
        M.read("0000000000000000000000000000000000000000", status="")


def test_rule_text_names_both_commits_and_the_three_files():
    assert "9bf28c5" in M.RULE and "d12108c" in M.RULE and all(n in M.RULE for n in M.H2_FILES)
