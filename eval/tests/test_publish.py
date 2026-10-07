"""eval/baselines/publish.py: a run counts as e1 only if its eval/ tree is the release tree recorded for e1."""
import subprocess

import pytest

from eval.baselines import publish


def git(d, *a):
    return subprocess.run(["git", *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture()
def repo(tmp_path):
    """R: release commit; C2: adds eval/RELEASES naming R (bookkeeping only); C3: changes scoring code."""
    d = tmp_path / "repo"
    (d / "eval").mkdir(parents=True)
    git(d, "init", "-q")
    git(d, "config", "user.email", "t@t")
    git(d, "config", "user.name", "t")
    (d / "eval" / "metrics.py").write_text("EVALUATOR = 'e1'\n")
    (d / "eval" / "VERSION").write_text("e1\n")
    git(d, "add", "-A")
    git(d, "commit", "-qm", "release")
    r = git(d, "rev-parse", "HEAD")
    (d / "eval" / "RELEASES").write_text(f"# evaluator release_commit\ne1 {r}\n")
    git(d, "add", "-A")
    git(d, "commit", "-qm", "record release")
    c2 = git(d, "rev-parse", "HEAD")
    (d / "eval" / "metrics.py").write_text("EVALUATOR = 'e1'\nX = 1\n")
    git(d, "add", "-A")
    git(d, "commit", "-qm", "change scoring")
    return d, r, c2, git(d, "rev-parse", "HEAD")


def meta(commit, **kw):
    return {"evaluator": "e1", "eval_commit": commit, "canary_gate": {"total": 17, "flagged": 17,
                                                                       "false_positives": []}} | kw


def test_release_tree_counts(repo):
    d, r, c2, _ = repo
    assert publish.status(meta(r), d) == "e1"
    assert publish.status(meta(c2), d) == "e1"  # RELEASES and VERSION are bookkeeping, not scoring code


def test_changed_scoring_code_is_informational(repo):
    d, _, _, c3 = repo
    s = publish.status(meta(c3), d)
    assert s.startswith("informational") and "differs from release" in s


def test_unknown_commit_dirty_tree_and_wrong_evaluator(repo):
    d, r, _, _ = repo
    assert "cannot compare" in publish.status(meta("0" * 40), d)
    assert "uncommitted" in publish.status(meta(r + "+dirty"), d)
    assert "evaluator differs" in publish.status(meta(r, evaluator="e1-draft"), d)


def test_ungated_or_subset_runs_are_informational(repo):
    d, r, _, _ = repo
    assert "gate skipped" in publish.status(meta(r, canary_gate="skipped (not a countable result)"), d)
    assert "subset" in publish.status(meta(r, subset=["a"]), d)


def test_release_commit_needs_a_record(repo):
    d, r, _, _ = repo
    (d / "eval" / "RELEASES").unlink()
    assert "no release commit" in publish.status(meta(r), d)
    (d / "eval" / "VERSION").write_text(f"e1 {r}\n")  # an approved commit in VERSION is not a release record
    assert "no release commit" in publish.status(meta(r), d)


def test_version_with_approved_commit_still_uses_releases(repo):
    d, r, _, c3 = repo
    (d / "eval" / "VERSION").write_text(f"e1 {c3}\n")
    assert publish.status(meta(r), d) == "e1"


def test_no_version_file(repo):
    d, r, _, _ = repo
    (d / "eval" / "VERSION").unlink()
    assert "VERSION missing" in publish.status(meta(r), d)
