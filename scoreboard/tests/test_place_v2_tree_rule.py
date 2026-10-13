"""The place-v2 tree rule since release h2 (scoreboard/tools/place_v2_tree_rule.py): each way it must fail, and the
three fixed commits it was written for. No test reads HEAD: a later release must not break these."""
import ast
import hashlib
import importlib.util
import json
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


# Release g1 (pcb-sy38 step 2, 2026-10-13): RULE_G1 beside RULE. Made-up trees and fixed commits; no test reads HEAD,
# and no test writes or deletes the real hash file (the gate's file is handed in).
G = {n: "9" * 40 for n in M.G1_FILES}                 # made-up blob ids "at 4507179"
G1_TREE = [M.BOOK, *M.H2_FILES, *M.G1_NEW]            # what git names in a tree with release g1
AT_G1_TREE = {**SAME, **G}                            # h2's other two at d12108c's ids, g1's four at 4507179's
FIXED = M.g1_rule_sha()


def _old_decide(names, at_tree, at_h2, status=""):
    """h2's decide as it stood before the g1 amendment (commit dde3602), copied literally."""
    names = sorted(set(names))
    outside = [n for n in names if n != M.BOOK and n not in M.H2_FILES]
    named = [n for n in names if n in M.H2_FILES]
    wrong = [n for n in named if not M.HEX.match(str(at_tree.get(n) or "")) or at_tree.get(n) != at_h2.get(n)]
    clean = status == ""
    return {"ok": clean and not outside and not wrong, "as_released": clean and not outside and not named,
            "outside_rule": outside, "h2_files_named": named, "h2_files_not_at_d12108c": wrong,
            "status_porcelain_eval": status, "diff_names": names}


OLD_KEYS = set(_old_decide([], SAME, SAME)) | {"rev", "suite_release", "h2_release"}
OLD_CASES = [([], SAME, SAME, ""), ([M.BOOK], SAME, SAME, ""), ([M.BOOK, *M.H2_FILES], SAME, SAME, ""),
             ([M.H2_FILES[0]], {**SAME, M.H2_FILES[0]: B}, SAME, ""), ([M.BOOK, "eval/metrics.py"], SAME, SAME, ""),
             ([M.H2_FILES[1]], {}, {}, ""), ([], SAME, SAME, " M eval/metrics.py")]


def test_a_tree_that_names_none_of_g1s_new_files_reads_as_before():
    for names, at_tree, at_h2, status in OLD_CASES:
        for fixed in ("", FIXED):  # the hash file plays no part there
            assert M.decide(names, at_tree, at_h2, status, G, fixed) == _old_decide(names, at_tree, at_h2, status)
        assert M.decide(names, at_tree, at_h2, status) == _old_decide(names, at_tree, at_h2, status)


def test_a_g1_tree_counts_only_with_all_four_files_at_4507179s_ids():
    d = M.decide(G1_TREE, AT_G1_TREE, SAME, "", G, FIXED)
    assert d["ok"] and not d["as_released"] and d["g1_files_not_at_4507179"] == [] and d["outside_rule"] == []
    assert d["g1_files_named"] == sorted(M.G1_FILES) and d["g1_rule"]["fixed"] and d["g1_release"] == "4507179"
    assert d["h2_files_not_at_d12108c"] == []              # eval/PROTOCOL.md is judged by g1's id in such a tree
    for n in M.G1_FILES:                                   # one of the four at another id, or not given by git
        for bad in (B, ""):
            x = M.decide(G1_TREE, {**AT_G1_TREE, n: bad}, SAME, "", G, FIXED)
            assert not x["ok"] and x["g1_files_not_at_4507179"] == [n]
    # eval/PROTOCOL.md still with h2's id beside g1's eval/compare.py: a mixed state
    x = M.decide(G1_TREE, {**AT_G1_TREE, "eval/PROTOCOL.md": A}, SAME, "", G, FIXED)
    assert not x["ok"] and x["g1_files_not_at_4507179"] == ["eval/PROTOCOL.md"]
    # one of the three named and right, the other three as at 9bf28c5: all four are asked for
    x = M.decide([M.BOOK, "eval/compare.py"], {**SAME, "eval/compare.py": G["eval/compare.py"]}, SAME, "", G, FIXED)
    assert not x["ok"] and len(x["g1_files_not_at_4507179"]) == 3 and "eval/compare.py" not in x["g1_files_not_at_4507179"]


def test_a_g1_tree_stops_on_anything_else():
    x = M.decide(G1_TREE + ["eval/metrics.py"], AT_G1_TREE, SAME, "", G, FIXED)
    assert not x["ok"] and x["outside_rule"] == ["eval/metrics.py"]
    assert not M.decide(G1_TREE, AT_G1_TREE, SAME, " M eval/compare.py", G, FIXED)["ok"]
    x = M.decide(G1_TREE, {**AT_G1_TREE, M.H2_FILES[1]: B}, SAME, "", G, FIXED)   # an h2 file edited after h2
    assert not x["ok"] and x["h2_files_not_at_d12108c"] == [M.H2_FILES[1]] and x["g1_files_not_at_4507179"] == []
    assert not M.decide(G1_TREE, AT_G1_TREE, SAME, "", None, FIXED)["ok"]          # git gave no id at 4507179
    assert not M.decide(G1_TREE, AT_G1_TREE, SAME, "", {n: "" for n in M.G1_FILES}, FIXED)["ok"]
    assert not M.decide(G1_TREE, AT_G1_TREE, SAME)["ok"]                           # called as before g1: never a pass


def test_protocol_at_g1s_id_without_the_three_new_files_stops():
    x = M.decide([M.BOOK, *M.H2_FILES], {**SAME, "eval/PROTOCOL.md": G["eval/PROTOCOL.md"]}, SAME, "", G, FIXED)
    assert not x["ok"] and x["h2_files_not_at_d12108c"] == ["eval/PROTOCOL.md"] and "g1_rule" not in x


def test_the_amendment_counts_only_with_its_hash_fixed(tmp_path):
    for fixed in ("", "0" * 64):
        x = M.decide(G1_TREE, AT_G1_TREE, SAME, "", G, fixed)
        assert not x["ok"] and not x["g1_rule"]["fixed"] and x["g1_files_not_at_4507179"] == []
    f = tmp_path / "tree-rule-g1.json"
    assert M.g1_fixed_sha(f) == ""                         # no file
    f.write_text("not json")
    assert M.g1_fixed_sha(f) == ""
    f.write_text(json.dumps({"sha256": FIXED}))
    assert M.g1_fixed_sha(f) == FIXED


def test_rule_g1_stands_beside_the_unchanged_rule():
    assert M.RULE_G1 != M.RULE and M.RULE_G1 not in M.RULE and "4507179" not in M.RULE
    assert all(x in M.RULE_G1 for x in ("4507179", "9bf28c5", "d12108c", *M.G1_FILES, *M.H2_FILES, "compare.aggregate",
                                        M.G1_HASH_FILE))
    assert FIXED == hashlib.sha256(M.RULE_G1.encode()).hexdigest() and M.G1_HASH_FILE.startswith("runs/")
    assert set(M.G1_NEW) < set(M.G1_FILES) and "eval/PROTOCOL.md" in M.G1_FILES and len(M.G1_FILES) == 4
    old = subprocess.run(["git", "show", "dde3602:scoreboard/tools/place_v2_tree_rule.py"], cwd=ROOT,
                         capture_output=True, text=True)
    if old.returncode != 0:
        pytest.skip("no git history here")
    g = {"__name__": "rule_at_dde3602", "__file__": str(ROOT / "scoreboard/tools/place_v2_tree_rule.py")}
    exec(compile(old.stdout, "rule_at_dde3602", "exec"), g)  # the tool before the amendment, from git
    assert g["RULE"] == M.RULE and g["H2_FILES"] == M.H2_FILES and (g["REL"], g["H2"]) == (M.REL, M.H2)
    for names, at_tree, at_h2, status in OLD_CASES:
        assert g["decide"](names, at_tree, at_h2, status) == M.decide(names, at_tree, at_h2, status, G, FIXED)


def test_fixed_commits_of_release_g1(tmp_path):
    if subprocess.run(["git", "rev-parse", "-q", "--verify", "4507179^{commit}"], cwd=ROOT,
                      capture_output=True).returncode != 0:
        pytest.skip("no git history here")
    fixed, none = tmp_path / "fixed.json", tmp_path / "none.json"
    fixed.write_text(json.dumps({"sha256": FIXED}))
    g1 = M.read("4507179", status="", g1_file=fixed)
    assert g1["ok"] and not g1["as_released"] and g1["g1_files_named"] == sorted(M.G1_FILES)
    assert g1["g1_files_not_at_4507179"] == [] and g1["outside_rule"] == [] and g1["h2_files_not_at_d12108c"] == []
    assert set(g1["diff_names"]) <= {M.BOOK, *M.H2_FILES, *M.G1_NEW}
    stop = M.read("4507179", status="", g1_file=none)      # no hash file: the amendment carries nothing
    assert not stop["ok"] and not stop["g1_rule"]["fixed"]
    before = M.read("4507179^", status="", g1_file=none)   # the commit before g1: RULE alone, with the old fields
    assert before["ok"] and set(before) == OLD_KEYS and not set(before["diff_names"]) & set(M.G1_NEW)
    for rev in ("9bf28c5", "d12108c"):
        assert set(M.read(rev, status="", g1_file=none)) == OLD_KEYS
    e7 = M.read("fdd5eef", status="", g1_file=fixed)       # names eval/tests/test_p1_release.py: still stops
    assert not e7["ok"] and e7["outside_rule"] and e7["g1_files_not_at_4507179"]


def test_what_the_why_sentence_says_of_eval_compare():
    """RULE_G1's why: between 9bf28c5 and 4507179 eval/compare.py differs in its docstring, GATE and decide() only;
    aggregate(), all that the files eval.place_suite can load use of it, is the same code."""
    def top(rev):
        r = subprocess.run(["git", "show", f"{rev}:eval/compare.py"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            pytest.skip("no git history here")
        out = {}
        for i, node in enumerate(ast.parse(r.stdout).body):
            name = getattr(node, "name", None)
            if name is None and isinstance(node, (ast.Assign, ast.AnnAssign)):
                name = getattr(node.targets[0] if isinstance(node, ast.Assign) else node.target, "id", None)
            if name is None and i == 0 and isinstance(node, ast.Expr):
                name = "__doc__"
            if name is not None:
                out[name] = ast.dump(node)
        return out
    old, new = top("9bf28c5"), top("4507179")
    assert "aggregate" in old and old["aggregate"] == new["aggregate"]
    assert {k for k in set(old) | set(new) if old.get(k) != new.get(k)} <= {"__doc__", "GATE", "decide"}
