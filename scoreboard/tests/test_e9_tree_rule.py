"""e9's tree rule (scoreboard/tools/e9_tree_rule.py; pcb-mrxc step 3): made-up trees, the frozen content file, fixed
commits, and ON PURPOSE one reading of the repository's working files (test_the_e9_tree_guard_passes_now)."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from eval.tests import test_p1_release as P
from scoreboard.tools import e9_tree_rule as G

ROOT = Path(__file__).resolve().parents[2]
C = {"eval/metrics.py": "1" * 40, "eval/VERSION": "2" * 40, "eval/suites/rs/x/x.json": "3" * 40}
REL = "e8 abc\n" + G.RELEASES_LINE + "comms/rfc/x.md\n"


def test_made_up_trees():
    assert G.decide(dict(C), REL, C)["ok"]
    assert G.decide({**C, "eval/RELEASES": "9" * 40}, REL + "rs line\n", C)["ok"]  # RELEASES may grow
    d = G.decide({**C, "eval/metrics.py": "4" * 40}, REL, C)
    assert not d["ok"] and d["wrong"] == ["eval/metrics.py"]
    d = G.decide({**C, "eval/new.py": "5" * 40}, REL, C)
    assert not d["ok"] and d["extra"] == ["eval/new.py"]
    d = G.decide({k: v for k, v in C.items() if k != "eval/VERSION"}, REL, C)
    assert not d["ok"] and d["missing"] == ["eval/VERSION"]
    assert not G.decide(dict(C), "e8 abc\n", C)["ok"]  # no e9 record line
    assert not G.decide(dict(C), "e9 " + "0" * 40 + "\n", C)["ok"]  # an e9 line naming another commit
    assert not G.decide(dict(C), REL, C, git_ok=False)["ok"]  # a git failure never reads as a pass
    assert not G.decide({}, REL, {})["ok"]  # an unreadable content file never reads as a pass


def test_h3_made_up_trees():
    """h3: e9's content with EXACTLY the h3 files at their h3 blobs passes; a partial h3 set, or h3 plus any other
    change, fails; an h3 path missing from the content gives no h3 form."""
    c = {**C, "eval/holdout.py": "a" * 40, "eval/PROTOCOL.md": "b" * 40}
    h3 = {"eval/holdout.py": "c" * 40, "eval/PROTOCOL.md": "d" * 40}
    d = G.decide(dict(c), REL, c, h3=h3)
    assert d["ok"] and d["content"] == "e9"  # e9's own bytes still pass
    d = G.decide({**c, **h3}, REL, c, h3=h3)
    assert d["ok"] and d["content"] == "e9+h3"
    d = G.decide({**c, "eval/holdout.py": "c" * 40}, REL, c, h3=h3)  # only one of the two h3 files
    assert not d["ok"] and d["content"] is None and d["wrong"] == ["eval/holdout.py"]
    d = G.decide({**c, **h3, "eval/metrics.py": "4" * 40}, REL, c, h3=h3)  # h3 + a scorer change
    assert not d["ok"] and "eval/metrics.py" in d["wrong"]
    d = G.decide({**c, **h3, "eval/new.py": "5" * 40}, REL, c, h3=h3)  # h3 + an added file
    assert not d["ok"] and d["extra"] == ["eval/new.py"]
    assert not G.decide({**c, **h3}, "e8 abc\n", c, h3=h3)["ok"]  # h3 still needs e9's record line
    assert not G.decide({**C, **h3}, REL, C, h3=h3)["ok"]  # h3 paths not in the content: no h3 form


def test_h3_list_is_the_ruled_one():
    """H3 names exactly the four files of the lead's ruling, each at a blob other than e9's; the two runner pins
    equal test_p1_release's (which changes by those two pins only)."""
    blobs = G.content(ROOT)
    assert sorted(G.H3) == ["eval/PROTOCOL.md", "eval/holdout.py", "eval/tests/test_holdout.py",
                            "eval/tests/test_p1_release.py"]
    assert all(p in blobs and blobs[p] != b for p, b in G.H3.items())
    assert all(G.H3[p] == P.E8_HIDDEN_FILES[p] for p in ("eval/holdout.py", "eval/tests/test_holdout.py"))
    assert not [p for p in G.H3 if p in P.E9_FILES or p in P.E9_READER_FILES]


def test_pin34_made_up_trees():
    """pin34 (pcb-it1r): the h3 form with EXACTLY the pin34 files at their pin34 blobs passes; pin34 without h3, a
    partial pin34 set, or pin34 plus another change fails; earlier forms still pass."""
    c = {**C, "eval/holdout.py": "a" * 40, "eval/PROTOCOL.md": "b" * 40, "eval/place_suite.py": "e" * 40}
    h3 = {"eval/holdout.py": "c" * 40, "eval/PROTOCOL.md": "d" * 40}
    pin = {"eval/PROTOCOL.md": "6" * 40, "eval/place_suite.py": "7" * 40, "eval/tests/test_new.py": "8" * 40}
    assert G.decide(dict(c), REL, c, h3=h3, pin34=pin)["content"] == "e9"
    assert G.decide({**c, **h3}, REL, c, h3=h3, pin34=pin)["content"] == "e9+h3"
    d = G.decide({**c, **h3, **pin}, REL, c, h3=h3, pin34=pin)
    assert d["ok"] and d["content"] == "e9+h3+pin34"
    d = G.decide({**c, **pin}, REL, c, h3=h3, pin34=pin)  # pin34 without h3's holdout.py
    assert not d["ok"] and d["content"] is None
    d = G.decide({**c, **h3, **{k: v for k, v in pin.items() if k != "eval/tests/test_new.py"}}, REL, c, h3=h3,
                 pin34=pin)  # a partial pin34 set
    assert not d["ok"]
    d = G.decide({**c, **h3, **pin, "eval/metrics.py": "4" * 40}, REL, c, h3=h3, pin34=pin)
    assert not d["ok"] and "eval/metrics.py" in d["wrong"]
    assert not G.decide({**c, **h3, **pin}, "e8 abc\n", c, h3=h3, pin34=pin)["ok"]  # still needs e9's line


def test_pin34_list_is_the_ruled_one():
    """PIN34 names the four files of the pin move; place_suite.py and the new test equal test_p1_release's pins;
    no scorer file of e9 is among them."""
    blobs = G.content(ROOT)
    assert sorted(G.PIN34) == ["eval/PROTOCOL.md", "eval/place_suite.py", "eval/tests/test_p1_release.py",
                               "eval/tests/test_place_pin_spec.py"]
    assert G.PIN34["eval/place_suite.py"] == P.E9_READER_FILES["eval/place_suite.py"] != blobs["eval/place_suite.py"]
    assert G.PIN34["eval/tests/test_place_pin_spec.py"] == P.PIN34_FILES["eval/tests/test_place_pin_spec.py"]
    assert "eval/tests/test_place_pin_spec.py" not in blobs
    assert all(G.PIN34[p] not in (blobs[p], G.H3[p]) for p in ("eval/PROTOCOL.md", "eval/tests/test_p1_release.py"))
    assert not [p for p in G.PIN34 if p in P.E9_FILES]


def test_the_content_file_is_the_pinned_one(tmp_path):
    f = ROOT / G.CONTENT_FILE
    assert hashlib.sha256(f.read_bytes()).hexdigest() == G.CONTENT_SHA
    blobs = G.content(ROOT)
    assert len(blobs) == 1001 and "eval/RELEASES" not in blobs
    assert all(blobs[p] == b for p, b in P.E9_FILES.items())
    # place_suite.py's reader pin moved with pin34 (pcb-it1r): that one path is checked against PIN34 instead
    assert all(blobs[p] == b for p, b in P.E9_READER_FILES.items() if p not in G.PIN34)
    assert all(G.PIN34[p] == b for p, b in P.E9_READER_FILES.items() if p in G.PIN34)
    assert not P.rs_problems(ROOT / "eval" / "suites" / "rs")  # the rs suites (manifests by blob id, overlay files by sha256) as pinned
    e9 = subprocess.run(["git", "hash-object", "--stdin"], input="e9\n", capture_output=True, text=True).stdout.strip()
    assert blobs["eval/VERSION"] == e9
    base, _, ok = G.tree_map(ROOT, G.RELEASE_COMMIT)
    assert ok and {p: b for p, b in base.items() if p != "eval/RELEASES"} == blobs  # exactly the release commit
    (tmp_path / "scoreboard" / "tools").mkdir(parents=True)  # a changed content file gives no content
    (tmp_path / G.CONTENT_FILE).write_text(f.read_text().replace(G.RELEASE_COMMIT, "0" * 40))
    assert G.content(tmp_path) == {}


def test_fixed_commits_fail():
    rel = G.read(ROOT, G.RELEASE_COMMIT)  # e9's release commit: right bytes, but its RELEASES has no e9 line yet
    assert not rel["ok"] and not rel["releases_has_e9_line"]
    assert rel["n_missing"] == rel["n_extra"] == rel["n_wrong"] == 0
    last = G.read(ROOT, "c6588b2")  # the referee's last eval/ commit: e8 in eval/VERSION
    assert not last["ok"] and last["wrong"] == ["eval/VERSION"]
    e8 = G.read(ROOT, "36bcfe2")  # e8's w1 commit
    assert not e8["ok"] and "eval/metrics.py" in e8["wrong"] and e8["n_missing"] > 0


def test_the_e9_tree_guard_passes_now():
    """ON PURPOSE the one test of this file that reads the repository's working files: an e9 run counts from a tree
    whose eval/ is e9's content (or e9's with h3's four files, H3) and whose RELEASES holds e9's line. Any other
    eval/ edit turns this red; a later eval/ content needs a new content file by RFC.
    Since e10 is recorded (eval/RELEASES, pcb-u6kj, 2026-10-21) the tree holds e10's content and e9 runs from it are
    refused, as they should be: this reading applies only while e9 is the newest evaluator line (e10's own guard
    test, scoreboard/tests/test_e10_tree_rule.py, reads the tree now)."""
    rel = (ROOT / "eval" / "RELEASES").read_text()
    newest = [ln.split()[0] for ln in rel.splitlines() if ln[:1] == "e" and ln.split()[0][1:].isdigit()]
    if newest and max(newest, key=lambda e: int(e[1:])) != "e9":
        import pytest
        pytest.skip(f"e9 superseded in eval/RELEASES (newest {max(newest, key=lambda e: int(e[1:]))})")
    d = G.read(ROOT, None)
    why = {k: d[k] for k in ("missing", "extra", "wrong", "releases_has_e9_line", "git_ok") if d.get(k) is not None}
    if not d["ok"] and _only_e10_stage():
        return  # e10 staged (pcb-u6kj, waits for the owner's eval/VERSION): the guard SHOULD stop e9 runs here
    assert d["ok"], f"e9's tree guard stops: {json.dumps(why)[:400]}"


def _only_e10_stage() -> bool:
    """pcb-u6kj step 2: True when the main tree differs from e9's content (+ H3, PIN34) only by the staged e10 files:
    test_p1_release.E10_FILES at their pinned blobs, the two rs2 suite folders (pinned by P.rs_problems), and
    test_p1_release.py itself (it holds those pins). Anything else under eval/ keeps the e9 test red."""
    tree, _, ok = G.tree_map(ROOT, None)
    want = {**G.content(ROOT), **G.H3, **G.PIN34}
    t = {p: b for p, b in tree.items() if p not in G.EXEMPT}
    rs2 = tuple(f"{P.RS_DIR}/{s}/" for s in ("dev-v2-rs2", "place-v2-rs2"))
    stage = {"eval/tests/test_p1_release.py"}
    if not ok or not want or [p for p in want if p not in t] or P.rs_problems(ROOT / P.RS_DIR):
        return False
    odd = [p for p, b in t.items() if want.get(p) != b and not p.startswith(rs2) and p not in stage
           and P.E10_FILES.get(p) != b]
    return not odd and all(t.get(p) == b for p, b in P.E10_FILES.items())


def test_the_e10_stage_exception_is_narrow(monkeypatch):
    """pcb-u6kj: _only_e10_stage accepts the live staged tree, and refuses it with one more eval/ file or with a
    staged file at a different blob."""
    real = G.tree_map(ROOT, None)
    if not _only_e10_stage():
        return  # no e10 stage in this tree (after the release step this test retires with the e9 guard)
    box = {"tree": dict(real[0], **{"eval/extra_probe.py": "0" * 40})}
    monkeypatch.setattr(G, "tree_map", lambda root=ROOT, rev=None: (box["tree"], real[1], real[2]))
    assert not _only_e10_stage()
    box["tree"] = dict(real[0], **{"eval/wide.py": "0" * 40})
    assert not _only_e10_stage()
    box["tree"] = dict(real[0])
    assert _only_e10_stage()
