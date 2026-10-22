"""e10's tree guard (scoreboard/tools/e10_tree_rule.py; pcb-u6kj, after the owner's eval/VERSION e10 in 6be720d5)."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from eval.tests import test_p1_release as P
from scoreboard.tools import e10_tree_rule as G

ROOT = Path(__file__).resolve().parents[2]
C = {"eval/metrics.py": "1" * 40, "eval/VERSION": "2" * 40, "eval/suites/rs/x/x.json": "3" * 40}
REL = "e9 abc\n" + G.RELEASES_LINE + "comms/rfc/x.md\n"


def test_made_up_trees():
    assert G.decide(dict(C), REL, C)["ok"]
    assert G.decide(dict(C, **{"eval/RELEASES": "9" * 40}), REL, C)["ok"]  # RELEASES is exempt
    d = G.decide({k: v for k, v in C.items() if k != "eval/VERSION"}, REL, C)
    assert not d["ok"] and d["missing"] == ["eval/VERSION"]
    d = G.decide(dict(C, **{"eval/new.py": "4" * 40}), REL, C)
    assert not d["ok"] and d["extra"] == ["eval/new.py"]
    d = G.decide(dict(C, **{"eval/metrics.py": "5" * 40}), REL, C)
    assert not d["ok"] and d["wrong"] == ["eval/metrics.py"]
    assert not G.decide(dict(C), "e9 abc\n", C)["releases_has_e10_line"]  # no e10 line: no pass
    assert not G.decide(dict(C), REL, {})["ok"]  # no content: never a pass
    assert not G.decide(dict(C), REL, C, git_ok=False)["ok"]


def test_the_content_file_is_the_pinned_one(tmp_path):
    f = ROOT / G.CONTENT_FILE
    assert hashlib.sha256(f.read_bytes()).hexdigest() == G.CONTENT_SHA
    blobs = G.content(ROOT)
    assert len(blobs) == 1552 and "eval/RELEASES" not in blobs
    e10 = subprocess.run(["git", "hash-object", "--stdin"], input="e10\n", capture_output=True, text=True).stdout.strip()
    assert blobs["eval/VERSION"] == e10
    base, _, ok = G.tree_map(ROOT, G.RELEASE_COMMIT)
    assert ok and {p: b for p, b in base.items() if p != "eval/RELEASES"} == blobs  # exactly the release commit
    assert all(blobs[p] == b for p, b in P.E10_FILES.items())  # the e10 files at their pinned blobs
    assert not P.rs_problems(ROOT / P.RS_DIR)  # rs and rs2 suites as pinned
    (tmp_path / "scoreboard" / "tools").mkdir(parents=True)  # a changed content file gives no content
    (tmp_path / G.CONTENT_FILE).write_text(f.read_text().replace(G.RELEASE_COMMIT, "0" * 40))
    assert G.content(tmp_path) == {}


def test_fixed_commits_fail():
    rel = G.read(ROOT, G.RELEASE_COMMIT)  # e10's release commit: right bytes, but its RELEASES has no e10 line yet
    assert not rel["ok"] and not rel["releases_has_e10_line"]
    assert rel["n_missing"] == rel["n_extra"] == rel["n_wrong"] == 0
    e9 = G.read(ROOT, "ab2f80ca")  # e9's release commit: e9 in eval/VERSION, no wide.py, no rs2 suites
    assert not e9["ok"] and "eval/VERSION" in e9["wrong"] and "eval/metrics.py" in e9["wrong"]
    assert e9["n_missing"] > 0 and e9["missing"][0].startswith("eval/suites/rs/dev-v2-rs2/")  # lists cut at SHOW


def test_the_e10_tree_guard_passes_now():
    """ON PURPOSE the one test of this file that reads the repository's working files: an e10 run counts from a tree
    whose eval/ is e10's content and whose RELEASES holds e10's line. Any other eval/ edit turns this red; a later
    eval/ content needs a new guard (or content file) by RFC, and this reading then retires the way e9's did.
    Since e11 is recorded (eval/RELEASES, pcb-zbd6, 2026-10-22) the tree holds e11's content and e10 runs from it are
    refused, as they should be (scoreboard/tests/test_e11_tree_rule.py reads the tree now)."""
    rel = (ROOT / "eval" / "RELEASES").read_text()
    newest = [ln.split()[0] for ln in rel.splitlines() if ln[:1] == "e" and ln.split()[0][1:].isdigit()]
    if newest and max(newest, key=lambda e: int(e[1:])) != "e10":
        import pytest
        pytest.skip(f"e10 superseded in eval/RELEASES (newest {max(newest, key=lambda e: int(e[1:]))})")
    d = G.read(ROOT, None)
    why = {k: d[k] for k in ("missing", "extra", "wrong", "releases_has_e10_line", "git_ok") if d.get(k) is not None}
    if not d["ok"] and _only_e11_stage():
        return  # e11 staged (pcb-nc4l step 3, waits for the owner's eval/VERSION): the guard SHOULD stop e10 runs
    assert d["ok"], f"e10's tree guard stops: {json.dumps(why)[:400]}"


def _only_e11_stage() -> bool:
    """pcb-nc4l step 3: True when the main tree differs from e10's content only by the staged e11 files:
    test_p1_release.E11_FILES and E11_READER_FILES at their pinned blobs, and test_p1_release.py itself (it holds
    those pins). Anything else under eval/ keeps this test red. e10 runs (the v37 confirm runs) run from a worktree
    at e10's release commit (eval/jobs/aa_runs.py checks its eval/ against that commit), never from this tree."""
    return G.only_e11_stage(ROOT) and not P.rs_problems(ROOT / P.RS_DIR)


def test_the_e11_stage_exception_is_narrow(monkeypatch):
    """pcb-nc4l: _only_e11_stage accepts the live staged tree, and refuses it with one more eval/ file."""
    real = G.tree_map(ROOT, None)
    if not _only_e11_stage():
        return  # no e11 stage in this tree (after the release step this test retires with the e10 guard)
    box = {"tree": dict(real[0], **{"eval/extra_probe.py": "0" * 40})}
    monkeypatch.setattr(G, "tree_map", lambda root=ROOT, rev=None: (box["tree"], real[1], real[2]))
    assert not _only_e11_stage()
