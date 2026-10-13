"""scoreboard/tools/rule_a_null_v21_e7.py on made-up runs: the two B sides, a condition 2 that can pass and fail,
the reading's counts, the control's difference list and the order of the steps."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load():
    sys.path.insert(0, str(ROOT / "scoreboard/tools"))
    sys.path.insert(0, str(ROOT))
    spec = importlib.util.spec_from_file_location("_rule_a_null_t", ROOT / "scoreboard/tools/rule_a_null_v21_e7.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = _load()
# pcb-sy38 step 0: these tests stay a pin of e7's comparison, so it comes from fdd5eef's blob in git and not from the
# live eval/ tree (scoreboard/tools/e7_compare.py). g1's own pin comes with the null run of the release's record step.
import e7_compare  # noqa: E402  (scoreboard/tools is on sys.path since _load)

compare = e7_compare.load()

META = {"suite": "made-up", "suite_role": "dev", "evaluator": "e7", "suite_sha256": "s", "budget": {"wall": 1},
        "hardware": "h", "kicad_version": "k"}


def tiers(clean=False, t2=0.9):
    return {"T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": t2, "T3_drc_errors": 0 if clean else 2,
            "T4_constraint_violations": None, "T5_wl_ratio": 1.0, "T5_vias": 4, "T5_runtime_s": 10.0,
            "clean_pass": clean, "flags": [], "evaluator": "e7"}


def champ(tmp_path, clean_by_run, n=56, t2_by_run=None):
    """3 made-up run files of n boards. clean_by_run: {board index: (c1, c2, c3)}; other boards are never clean."""
    paths, shas = [], []
    for k in range(3):
        rows = [{"board": f"b{i:02d}", "seed": 0, "run": k + 1,
                 "tiers": tiers(clean_by_run.get(i, (False,) * 3)[k], (t2_by_run or {}).get(i, (0.9,) * 3)[k])}
                for i in range(n)]
        p = tmp_path / f"c{k + 1}.json"
        p.write_text(json.dumps({"meta": META | {"candidate": f"c{k + 1}"}, "rows": rows}))
        paths.append(str(p))
        shas.append(hashlib.sha256(p.read_bytes()).hexdigest())
    return {"paths": paths, "shas": shas, "role": "dev", "rows": n}


def test_own_bar_takes_all_three_runs_and_leave_one_out_the_other_two(tmp_path):
    ch, problems = champ(tmp_path, {}, n=4), []
    a, b = M.side_docs(ch, "own bar", 2, problems)
    assert {r["run"] for r in a["rows"]} == {2} and len(a["rows"]) == 4
    assert sorted(r["run"] for r in b["rows"]) == [1] * 4 + [2] * 4 + [3] * 4
    a, b = M.side_docs(ch, "leave one out", 2, problems)
    assert {r["run"] for r in a["rows"]} == {2} and sorted(r["run"] for r in b["rows"]) == [1] * 4 + [3] * 4
    assert problems == []


def test_condition_2_passes_for_equal_runs_and_fails_on_one_flip_board(tmp_path):
    same = champ(tmp_path, {0: (True, True, True)})
    ln = M.line("s", "own bar", 1, *M.side_docs(same, "own bar", 1, []), compare, [])
    assert not ln["cond2_fails"] and ln["cond2_failing_parts"] == [] and ln["a_clean"] == 1
    flip = champ(tmp_path, {0: (False, True, True)})
    problems = []
    low = M.line("s", "own bar", 1, *M.side_docs(flip, "own bar", 1, problems), compare, problems)
    assert low["cond2_fails"] and low["cond2_failing_parts"] == ["clean share"]
    assert low["a_clean_below_b"] == ["b00"] and low["a_clean"] == 0
    high = M.line("s", "own bar", 2, *M.side_docs(flip, "own bar", 2, problems), compare, problems)
    assert not high["cond2_fails"] and high["a_clean_above_b"] == ["b00"] and problems == []


def test_a_t2_fall_is_named_as_the_failing_part(tmp_path):
    ch = champ(tmp_path, {}, t2_by_run={i: (0.5, 0.9, 0.9) for i in range(10)})
    ln = M.line("s", "leave one out", 1, *M.side_docs(ch, "leave one out", 1, []), compare, [])
    assert ln["cond2_fails"] and ln["cond2_failing_parts"] == ["T2"]


def test_reading_counts_each_side_and_names_the_part():
    def ln(side, k, parts):
        return {"suite": "dev-v2", "side": side, "run": k, "cond2_fails": bool(parts), "cond2_failing_parts": parts}
    lines = [ln("own bar", 1, ["clean share"]), ln("own bar", 2, []), ln("own bar", 3, []),
             ln("leave one out", 1, ["clean share", "T2"]), ln("leave one out", 2, ["T2"]), ln("leave one out", 3, []),
             ln("v22 (control)", "-", ["clean share"])]
    r = M.reading(lines, ["dev-v2"])["dev-v2"]
    assert (r["own_bar_fails"], r["leave_one_out_fails"]) == (1, 2)
    assert r["sentence"] == ("condition 2 fails for the champion's own run in 1 of 3 (own bar) and 2 of 3 "
                             "(leave one out) on dev-v2")
    assert r["failing"] == ["c1 own bar: clean share", "c1 leave one out: clean share and T2", "c2 leave one out: T2"]


def test_control_lists_what_differs_from_the_published_result(tmp_path):
    ch = champ(tmp_path, {0: (False, True, True)})
    first = {"run": ch["paths"][0], "sha256": ch["shas"][0]}
    dec, _ = M.VR.rule_a(M.BP.load(ch["paths"][0]), M.BP.merge_runs(ch["paths"])[0], compare)
    pub = {"deciding_suite": "made-up", "rows": {"first": {"s": first}, "second": []},
           "rule_A": {"by_suite": {"s": M.VR.rnd(dec)}}}
    assert M.control("s", ch, pub, compare, [])["reproduces_published"]
    pub["rule_A"]["by_suite"]["s"]["wins"] += 1
    ln = M.control("s", ch, pub, compare, [])
    assert not ln["reproduces_published"] and ln["differs_from_published"] == ["wins"]
    problems = []
    pub["rows"]["first"]["s"] = first | {"sha256": "0" * 64}
    M.control("s", ch, pub, compare, problems)
    assert problems and "sha256" in problems[0]


def test_a_changed_run_file_stops(tmp_path):
    ch = champ(tmp_path, {}, n=4)
    ch["shas"][1] = "0" * 64
    with pytest.raises(SystemExit):
        M.side_docs(ch, "own bar", 1, [])


def test_no_call_before_the_reading_is_hashed(monkeypatch, tmp_path):
    monkeypatch.setattr(M, "SCR", tmp_path)
    problems = []
    assert M.need_rules(problems) == {} and "rules-hash.json is missing" in problems[0]
    monkeypatch.setattr(M, "DRAFT", tmp_path / "draft.md")
    (tmp_path / "draft.md").write_text(M.READING)
    (tmp_path / "rules-hash.json").write_text(json.dumps(M.rules_state()))
    problems = []
    M.need_rules(problems)
    assert problems == []
    monkeypatch.setattr(M, "READING", M.READING + "N8. one more word\n")
    M.need_rules(problems)
    assert problems and "changed after it was hashed" in problems[0]
