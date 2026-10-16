"""e8's tree rule (scoreboard/tools/e8_tree_rule.py; pcb-n0h7 S6b): made-up trees, the frozen content file, fixed
commits, and ON PURPOSE one reading of the repository's HEAD (test_the_e8_tree_guard_passes_on_HEAD)."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from eval.tests import test_p1_release as P
from scoreboard.tools import e8_tree_rule as G
from scoreboard.tools import e9_tree_rule as E9

ROOT = Path(__file__).resolve().parents[2]
C = {"eval/metrics.py": "1" * 40, "eval/VERSION": "2" * 40, "eval/suites/w1/x/x.json": "3" * 40}
REL = "e7 abc\n" + G.RELEASES_LINE + "comms/rfc/x.md\n"


def test_made_up_trees():
    assert G.decide(dict(C), REL, C)["ok"]
    assert G.decide({**C, "eval/RELEASES": "9" * 40}, REL + "w1 line\n", C)["ok"]  # RELEASES may grow
    d = G.decide({**C, "eval/metrics.py": "4" * 40}, REL, C)
    assert not d["ok"] and d["wrong"] == ["eval/metrics.py"]
    d = G.decide({**C, "eval/new.py": "5" * 40}, REL, C)
    assert not d["ok"] and d["extra"] == ["eval/new.py"]
    d = G.decide({k: v for k, v in C.items() if k != "eval/VERSION"}, REL, C)
    assert not d["ok"] and d["missing"] == ["eval/VERSION"]
    assert not G.decide(dict(C), "e7 abc\n", C)["ok"]  # no e8 record line
    assert not G.decide(dict(C), REL, C, git_ok=False)["ok"]  # a git failure never reads as a pass
    assert not G.decide({}, REL, {})["ok"]  # an unreadable content file never reads as a pass


def test_the_content_file_is_the_pinned_one(tmp_path):
    f = ROOT / G.CONTENT_FILE
    assert hashlib.sha256(f.read_bytes()).hexdigest() == G.CONTENT_SHA
    blobs = G.content(ROOT)
    assert len(blobs) == 440 and sum(p.startswith(G.W1_DIR) for p in blobs) == 346 and "eval/RELEASES" not in blobs
    assert all(blobs[p] == b for p, b in P.E8_READER_FILES.items())
    # S7a's hidden-test plumbing; since h3 (pcb-981x) the live pins of h3's files are h3's, so those two are held to
    # e9's record of them (the pre-h3 bytes, unchanged from e8)
    e9 = E9.content(ROOT)
    assert all(blobs[p] == (e9[p] if p in E9.H3 else b) for p, b in P.E8_HIDDEN_FILES.items())
    assert all(blobs[f"{P.W1_DIR}/{s}/{s}.json"] == b for s, b in P.W1_MANIFESTS.items())
    assert all(blobs[p] == b for p, b in P.E8_FILES.items())
    e8 = subprocess.run(["git", "hash-object", "--stdin"], input="e8\n", capture_output=True, text=True).stdout.strip()
    assert blobs["eval/VERSION"] == e8
    (tmp_path / "scoreboard" / "tools").mkdir(parents=True)  # a changed content file gives no content
    (tmp_path / G.CONTENT_FILE).write_text(f.read_text().replace(G.RELEASE_COMMIT, "0" * 40))
    assert G.content(tmp_path) == {}


def test_fixed_commits_fail_by_content():
    rel = G.read(ROOT, G.RELEASE_COMMIT)  # e8's release commit: before the w1 files and the readers
    assert not rel["ok"] and rel["n_missing"] == 348 and rel["n_extra"] == 0
    assert rel["wrong"] == ["eval/e2e.py", "eval/holdout.py", "eval/holdout_place.py", "eval/place_suite.py",
                            "eval/run_suite.py", "eval/tests/test_holdout.py", "eval/tests/test_holdout_place.py",
                            "eval/tests/test_p1_release.py"]
    e7 = G.read(ROOT, "44e5961")  # the last main-tree commit under e7
    assert not e7["ok"] and "eval/VERSION" in e7["wrong"] and "eval/metrics.py" in e7["wrong"]


def test_the_e8_tree_guard_passes_on_HEAD():
    """ON PURPOSE the one test of this file that reads the repository's HEAD (never the working files): an e8 run
    counts from a committed tree whose eval/ is e8's content. A step that edits eval/ turns this red until the driver
    commits it, naming only the files the step edits; any later eval/ edit needs a new content file by RFC.
    Since e9 is recorded (eval/RELEASES, pcb-mrxc step 3, 2026-10-15) HEAD holds e9's content: this reading applies
    only while e8 is the newest evaluator line (e9's own guard test reads the tree now)."""
    rel = subprocess.run(["git", "show", "HEAD:eval/RELEASES"], cwd=ROOT, capture_output=True, text=True).stdout
    newest = [ln.split()[0] for ln in rel.splitlines() if ln[:1] == "e" and ln.split()[0][1:].isdigit()]
    if newest and max(newest, key=lambda e: int(e[1:])) != "e8":
        import pytest
        pytest.skip(f"e8 superseded at HEAD (newest {max(newest, key=lambda e: int(e[1:]))})")
    d = G.read(ROOT, "HEAD")
    why = {k: d[k] for k in ("missing", "extra", "wrong", "releases_has_e8_line", "git_ok") if d.get(k) is not None}
    assert d["ok"], f"e8's tree guard stops at HEAD: {json.dumps(why)[:400]}"
