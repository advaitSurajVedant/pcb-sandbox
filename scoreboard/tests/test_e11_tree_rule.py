"""e11's tree guard (scoreboard/tools/e11_tree_rule.py; pcb-zbd6, after the owner's eval/VERSION e11 in 88a24b80)."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from eval.tests import test_p1_release as P
from scoreboard.tools import e11_tree_rule as G

ROOT = Path(__file__).resolve().parents[2]
C = {"eval/metrics.py": "1" * 40, "eval/VERSION": "2" * 40, "eval/pours.py": "3" * 40}
REL = "e10 abc\n" + G.RELEASES_LINE + "comms/rfc/x.md\n"


def test_made_up_trees():
    assert G.decide(dict(C), REL, C)["ok"]
    assert G.decide(dict(C, **{"eval/RELEASES": "9" * 40}), REL, C)["ok"]  # RELEASES is exempt
    d = G.decide({k: v for k, v in C.items() if k != "eval/pours.py"}, REL, C)
    assert not d["ok"] and d["missing"] == ["eval/pours.py"]
    d = G.decide(dict(C, **{"eval/new.py": "4" * 40}), REL, C)
    assert not d["ok"] and d["extra"] == ["eval/new.py"]
    d = G.decide(dict(C, **{"eval/metrics.py": "5" * 40}), REL, C)
    assert not d["ok"] and d["wrong"] == ["eval/metrics.py"]
    assert not G.decide(dict(C), "e10 abc\n", C)["releases_has_e11_line"]  # no e11 line: no pass
    assert not G.decide(dict(C), REL, {})["ok"]  # no content: never a pass
    assert not G.decide(dict(C), REL, C, git_ok=False)["ok"]


def test_the_content_file_is_the_pinned_one(tmp_path):
    f = ROOT / G.CONTENT_FILE
    assert hashlib.sha256(f.read_bytes()).hexdigest() == G.CONTENT_SHA
    blobs = G.content(ROOT)
    assert len(blobs) == 1558 and "eval/RELEASES" not in blobs
    e11 = subprocess.run(["git", "hash-object", "--stdin"], input="e11\n", capture_output=True, text=True).stdout.strip()
    assert blobs["eval/VERSION"] == e11
    base, _, ok = G.tree_map(ROOT, G.RELEASE_COMMIT)
    assert ok and {p: b for p, b in base.items() if p != "eval/RELEASES"} == blobs  # exactly the release commit
    staged = {**P.E11_FILES, **P.E11_READER_FILES}
    assert staged and all(blobs.get(p) == b for p, b in staged.items())  # the staged e11 files at their pinned blobs
    assert not P.rs_problems(ROOT / P.RS_DIR)  # rs and rs2 suites as pinned (e11 adds no suite)
    (tmp_path / "scoreboard" / "tools").mkdir(parents=True)  # a changed content file gives no content
    (tmp_path / G.CONTENT_FILE).write_text(f.read_text().replace(G.RELEASE_COMMIT, "0" * 40))
    assert G.content(tmp_path) == {}


def test_fixed_commits_fail():
    rel = G.read(ROOT, G.RELEASE_COMMIT)  # e11's release commit: right bytes, but its RELEASES has no e11 line yet
    assert not rel["ok"] and not rel["releases_has_e11_line"] and rel["content"] == "e11"
    assert rel["n_missing"] == rel["n_extra"] == rel["n_wrong"] == 0
    e10 = G.read(ROOT, "6be720d5")  # e10's release commit: e10 in eval/VERSION, no pours.py, no structure.py
    assert not e10["ok"] and "eval/VERSION" in e10["wrong"] and "eval/metrics.py" in e10["wrong"]
    assert "eval/pours.py" in e10["missing"] and "eval/structure.py" in e10["missing"]


def test_the_e11_tree_guard_passes_now():
    """ON PURPOSE the one test of this file that reads the repository's working files: an e11 run counts from a tree
    whose eval/ is e11's content and whose RELEASES holds e11's line. Any other eval/ edit turns this red; a later
    eval/ content needs a new guard (or content file) by RFC, and this reading then retires the way e10's did."""
    rel = (ROOT / "eval" / "RELEASES").read_text()
    newest = [ln.split()[0] for ln in rel.splitlines() if ln[:1] == "e" and ln.split()[0][1:].isdigit()]
    if newest and max(newest, key=lambda e: int(e[1:])) != "e11":
        import pytest
        pytest.skip(f"e11 superseded in eval/RELEASES (newest {max(newest, key=lambda e: int(e[1:]))})")
    d = G.read(ROOT, None)
    why = {k: d[k] for k in ("missing", "extra", "wrong", "releases_has_e11_line", "git_ok") if d.get(k) is not None}
    if not d["ok"] and _only_e12_stage():
        return  # e12 staged (pcb-932l step 2, waits for the owner's eval/VERSION): the guard SHOULD stop e11 runs here
    assert d["ok"], f"e11's tree guard stops: {json.dumps(why)[:400]}"


def _only_e12_stage() -> bool:
    """pcb-932l step 2: True when the main tree differs from e11's content only by the staged e12 files:
    test_p1_release.E12_FILES and E12_READER_FILES at their pinned blobs, and test_p1_release.py itself (it holds
    those pins). Anything else under eval/ keeps this test red. e11 runs run from a worktree at e11's release commit
    (eval/jobs/aa_runs.py), never from this tree."""
    return G.only_e12_stage(ROOT) and not P.rs_problems(ROOT / P.RS_DIR)


def test_the_e12_stage_exception_is_narrow(monkeypatch):
    """pcb-932l: _only_e12_stage accepts the live staged tree, and refuses it with one more eval/ file."""
    real = G.tree_map(ROOT, None)
    if not _only_e12_stage():
        return  # no e12 stage in this tree (after the release step this test retires with the e11 guard)
    box = {"tree": dict(real[0], **{"eval/extra_probe.py": "0" * 40})}
    monkeypatch.setattr(G, "tree_map", lambda root=ROOT, rev=None: (box["tree"], real[1], real[2]))
    assert not _only_e12_stage()
