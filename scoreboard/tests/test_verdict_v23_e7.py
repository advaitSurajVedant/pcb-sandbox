"""scoreboard/tools/verdict_v23_e7.py on MADE-UP rows only (no v23 row exists in any test): each case is a named
test with its expected word. The one test that reads stored rows reads published v22 and v21 rows, with v22's own
rows standing in on the candidate side, to walk the real paths and rule A."""
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("verdict_v23_e7", ROOT / "scoreboard/tools/verdict_v23_e7.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)


def _e7_compare():
    spec = importlib.util.spec_from_file_location("e7_compare", ROOT / "scoreboard/tools/e7_compare.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.load()


E7_COMPARE, TOOLS_OWN_GUARD = _e7_compare(), T.release_compare


@pytest.fixture(autouse=True)
def guard_reading_handed_in(monkeypatch):
    """pcb-sy38 step 0: no test of this file reads the live eval/ tree. What the tool's guard (release_compare) hands
    on, no problem and e7's comparison, is handed in, the comparison from fdd5eef's blob in git: a step that edits
    eval/ and a later release of the comparison cannot move these tests. The guard itself is not edited and has its
    own tests on made-up tree states at the end of this file."""
    monkeypatch.setattr(T, "release_compare", lambda problems: E7_COMPARE)

B2 = [f"b{i:02d}" for i in range(1, 13)]           # the made-up deciding suite: 12 real boards
SIX2, FLIP2 = ["b01", "b02"], ["b03", "b04", "b05"]  # two v22 rows; clean-flip boards of the noise file
G1 = {"g01": "real", "g02": "real", "s01": "synthetic", "s02": "synthetic", "s03": "synthetic", "s04": "synthetic"}
CLEAN, NOT_CLEAN = dict(t2=1.0, clean=True), dict(t2=1.0, clean=False)
NONE = "none of the three Gain rules is met"


def meta(suite, role):
    return {"evaluator": "e7", "eval_commit": "fdd5eef0000", "suite": suite, "suite_sha256": "x" + suite,
            "budget": {"s": 300}, "hardware": "made-up", "kicad_version": "9.0", "suite_role": role,
            "canary_gate": {"total": 21, "flagged": 21, "false_positives": []}, "started": "t0", "finished": "t1"}


def row(board, t2=0.9, clean=False, t0=True, t1=0, flags=None, status="ok"):
    tiers = {"evaluator": "e7", "T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2,
             "T3_drc_errors": 0 if clean else 2, "clean_pass": clean,
             "flags": flags if flags is not None else ([] if clean else ["T3"]), "detail": {}}
    return {"board": board, "seed": 0, "status": status, "input_sha256": "in-" + board, "routed_sha256": "out",
            "runtime_s": 10.0, "tiers": tiers,
            "candidate_info": {"fallback": {"before": 3, "batches": [1, 2], "after": 1, "tried": 2, "added": 2}}}


def base(boards):
    """v22's made-up rows: b06, b07 and the synthetic boards clean at 1.0; guard real .95; the rest .90, not clean."""
    return {b: dict(CLEAN) if b in ("b06", "b07") or b.startswith("s") else dict(t2=0.95 if b.startswith("g") else 0.9)
            for b in boards}


def summary(path, suite, role, rows_kw):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"meta": meta(suite, role),
                                "rows": [row(b, **kw) for b, kw in rows_kw.items() if kw is not None]}))


def both(board, **kw):
    return {("p1", board): kw, ("p2", board): kw}


def tree(tmp, v23=None, v22=None, guard=None, spreads=None, published=None, extra=None, rules=True):
    """A made-up tree and its cfg. v23: {(pass, board): kwargs, or None for no row}; v22, guard: {board: kwargs}."""
    r2, r1, v23, sp = base(B2) | (v22 or {}), base(G1), v23 or {}, spreads or {}
    summary(tmp / "v22/dev-v2/summary.json", "dev-v2", "dev", r2)
    summary(tmp / "v22/dev/summary.json", "dev-v1", "guard", r1)
    summary(tmp / "v22rr/dev-v2/summary.json", "dev-v2", "dev", {b: r2[b] for b in SIX2})
    for k in ("p1", "p2"):
        summary(tmp / f"v23{k}/dev-v2/summary.json", "dev-v2", "dev", {b: v23.get((k, b), r2[b]) for b in B2})
    summary(tmp / "v23p1/dev/summary.json", "dev-v1", "guard", r1 | (guard or {}))
    (tmp / "noise2.json").write_text(json.dumps({
        "boards": {b: {"group": "real", "T2_spread": sp.get(b, 0.0)} for b in B2},
        "groups": {"real": {"noise_floor": 0.005145, "clean_flip_boards": FLIP2}}}))
    (tmp / "noise1.json").write_text(json.dumps({
        "boards": {b: {"group": g, "T2_spread": 0.0} for b, g in G1.items()},
        "groups": {"real": {"noise_floor": 0.005}, "synthetic": {"noise_floor": 0.005}}}))
    pub = {"gain": {"use_mean_T2": round(sum(r2[b]["t2"] for b in B2) / len(B2), 6)},
           "gain_dev_v1_real_informational": {"use_mean_T2": 0.95}, "never_a_gain": {"synthetic": {"use_mean_T2": 1.0}}}
    (tmp / "published.json").write_text(json.dumps(pub | (published or {})))
    cfg = {"out": str(tmp / "out"), "published": str(tmp / "published.json"),
           "ref_first": {"dev-v2": str(tmp / "v22/dev-v2/summary.json"), "dev-v1": str(tmp / "v22/dev/summary.json")},
           "ref_second": str(tmp / "v22rr/dev-v2/summary.json"),
           "cand": {"p1": str(tmp / "v23p1/dev-v2/summary.json"), "p2": str(tmp / "v23p2/dev-v2/summary.json"),
                    "dev-v1": str(tmp / "v23p1/dev/summary.json")},
           "noise": {"dev-v2": str(tmp / "noise2.json"), "dev-v1": str(tmp / "noise1.json")}} | (extra or {})
    (tmp / "cfg.json").write_text(json.dumps(cfg))
    if rules:
        assert T.main(["rules", "--cfg", str(tmp / "cfg.json")]) == 0
    return str(tmp / "cfg.json")


def run(tmp, capsys, cfg, step="verdict", *flags):
    capsys.readouterr()
    rc = T.main([step, "--cfg", cfg, *flags])
    printed = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    sp = tmp / "out/verdict-summary.json"
    return rc, printed, json.loads(sp.read_text()) if sp.exists() else None


def verdict(tmp, capsys, **kw):
    return run(tmp, capsys, tree(tmp, **kw))


def raised(by, boards=("b08", "b09", "b10")):
    """v23 rows that lift the made-up mean (12 boards, v22 mean .916667, rule 1 needs +.01): by .05 = +.0125."""
    out = {}
    for b in boards:
        out |= both(b, t2=0.9 + by)
    return out


# ------------------------------------------------ the Referee's four: a yes by each rule, a no, a never item
def test_no_when_nothing_moves(tmp_path, capsys):
    rc, _, s = verdict(tmp_path, capsys)
    assert rc == 0 and s["line_gain"] == {"verdict": "no", "rule": NONE, "vs": T.VS}
    assert s["gain"]["n"] == 12 and s["gain"]["needed"] == 0.01 and s["rule_A"] is None


def test_yes_by_rule_1(tmp_path, capsys):
    rc, printed, s = verdict(tmp_path, capsys, v23=raised(0.05))
    lg = s["line_gain"]
    assert rc == 0 and lg["verdict"] == "yes" and lg["rule"] == "rule 1: real mean T2 +0.0125, needed +0.0100"
    assert s["gain"]["rules"] == {"1_mean_T2": True, "2_became_clean": False, "3_rise_010": False}
    assert printed["line_gain"] == lg and set(lg) == {"verdict", "rule", "vs"}


def test_b_yes_by_rule_2_on_two_boards_outside_the_flip_boards(tmp_path, capsys):
    _, _, s = verdict(tmp_path, capsys, v23=both("b08", t2=0.9, clean=True) | both("b09", t2=0.9, clean=True))
    g = s["gain"]
    assert g["rule2_strict"] and g["rule2_as_written"] and g["became_clean_strict"] == ["b08", "b09"]
    assert s["line_gain"]["verdict"] == "yes" and s["line_gain"]["rule"].startswith("rule 2: 2 real boards outside")
    assert "not settled" not in s["line_gain"]["rule"]


def test_yes_by_rule_3(tmp_path, capsys):
    _, _, s = verdict(tmp_path, capsys, v23=both("b08", t2=1.0))        # +.10 in both rows; mean +.0083 < .01
    assert s["gain"]["rules"] == {"1_mean_T2": False, "2_became_clean": False, "3_rise_010": True}
    assert s["line_gain"]["verdict"] == "yes" and s["line_gain"]["rule"].startswith("rule 3: 1 real boards up by 0.10")


def test_never_a_new_T1_failure_is_no_whatever_the_rules_read(tmp_path, capsys):
    _, _, s = verdict(tmp_path, capsys, v23=raised(0.05) | {("p2", "b10"): dict(t2=0.95, t1=1)})
    lg = s["line_gain"]
    assert s["gain"]["rules"]["1_mean_T2"] and lg["verdict"] == "no"
    assert lg["rule"].startswith("never a gain: new T1 failure on dev-v2:b10") and "met otherwise: 1_mean_T2" in lg["rule"]


def test_never_a_new_T0_failure_in_a_guard_row(tmp_path, capsys):
    _, _, s = verdict(tmp_path, capsys, v23=raised(0.05), guard={"g01": dict(t2=None, t0=False, flags=["error"])})
    assert s["line_gain"]["verdict"] == "no" and "new T0 failure on dev-v1:g01" in s["line_gain"]["rule"]
    assert s["error_rows"] == ["dev-v1:g01"] and "real" in s["never_a_gain"]["guard_fall"]   # an error row is T2 0


def test_a_failure_that_a_v22_row_also_has_is_not_new(tmp_path, capsys):
    _, _, s = verdict(tmp_path, capsys, v22={"b11": dict(t2=0.9, t1=2)}, v23=raised(0.05) | both("b11", t2=0.9, t1=2))
    assert s["never_a_gain"]["new_T1_failures"] == [] and s["line_gain"]["verdict"] == "yes"


# ------------------------------------------------ a missing second row, and the two cases beside it
@pytest.mark.parametrize("second", [None, dict(status="timeout")])
def test_missing_second_row_cannot_count_in_v23s_favour(tmp_path, capsys, second):
    v23 = {("p1", "b08"): dict(CLEAN), ("p2", "b08"): second} | both("b09", t2=0.9, clean=True)
    _, _, s = verdict(tmp_path, capsys, v23=v23)
    g = s["gain"]
    assert g["one_row_boards"] == ["b08"] and g["became_clean"] == ["b09"] and g["rise_010"] == []
    assert s["line_gain"] == {"verdict": "no", "rule": NONE, "vs": T.VS}
    e = {x["board"]: x for x in json.loads((tmp_path / "out/verdict-boards.json").read_text())["entries"]["dev-v2"]}
    assert e["b08"]["n_runs"] == 1 and e["b08"]["use_T2"] == 1.0          # its T2 is its one row's
    assert s["rows"]["v23"]["p2"]["censored" if second else "missing"] == ["b08"]


def test_a_dev_v2_board_with_no_scored_row_stops_with_no_word_and_no_number(tmp_path, capsys):
    rc, printed, s = verdict(tmp_path, capsys, v23=raised(0.05) | {("p1", "b11"): None, ("p2", "b11"): dict(status="timeout")})
    assert rc == 1 and s is None and "no scored v23 row" in printed["problems"][0]
    assert set(printed) == {"step", "check", "problems", "n_problems", "stage_reached"}


def test_a_guard_board_with_no_scored_row_stops(tmp_path, capsys):
    rc, printed, s = verdict(tmp_path, capsys, guard={"s02": None})
    assert rc == 1 and s is None and "the guard cannot be read" in printed["problems"][0]


def test_clean_in_exactly_one_v23_row_neither_counts_nor_blocks(tmp_path, capsys):
    v23 = ({("p1", "b08"): dict(t2=0.9, clean=True), ("p1", "b06"): dict(NOT_CLEAN)}
           | both("b09", t2=0.9, clean=True) | both("b10", t2=0.9, clean=True))
    _, _, s = verdict(tmp_path, capsys, v23=v23)
    g = s["gain"]
    assert g["mixed_clean"] == ["b06", "b08"] and g["became_clean"] == ["b09", "b10"] and g["became_unclean"] == []
    assert s["line_gain"]["verdict"] == "yes" and s["line_gain"]["rule"].startswith("rule 2: 2 real boards")


def test_a_flip_board_clean_in_exactly_one_v23_row_neither_counts_nor_blocks(tmp_path, capsys):
    one, two = {("p1", "b03"): dict(t2=0.9, clean=True)}, both("b08", t2=0.9, clean=True)
    _, _, s = verdict(tmp_path / "with", capsys, v23=one | two | both("b09", t2=0.9, clean=True))
    g = s["gain"]
    assert g["mixed_clean"] == ["b03"] and g["became_clean_flip_boards"] == [] and g["rule2_strict"] and g["rule2_as_written"]
    _, _, s = verdict(tmp_path / "alone", capsys, v23=one | two)        # one row is no "became clean" as written either
    assert not s["gain"]["rule2_as_written"] and s["line_gain"] == {"verdict": "no", "rule": NONE, "vs": T.VS}
    v23 = {("p2", "b05"): dict(NOT_CLEAN)} | two | both("b09", t2=0.9, clean=True)   # clean in v22, unclean in ONE v23 row
    _, _, s = verdict(tmp_path / "was-clean", capsys, v22={"b05": dict(CLEAN)}, v23=v23)
    assert s["gain"]["mixed_clean"] == ["b05"] and s["gain"]["became_unclean"] == [] and s["line_gain"]["verdict"] == "yes"


def test_the_rules_step_opens_no_row_of_either_version(tmp_path):
    cfg = tree(tmp_path, rules=False)
    for d in ("v22", "v22rr", "v23p1", "v23p2"):
        shutil.rmtree(tmp_path / d)
    assert T.main(["rules", "--cfg", cfg]) == 0 and (tmp_path / "out/rules-hash.json").exists()


# ------------------------------------------------ the lead's seven, (a) to (g); (b) is above
def test_a_rule2_yes_only_through_a_flip_board_is_no_and_named_not_settled(tmp_path, capsys):
    _, _, s = verdict(tmp_path, capsys, v23=both("b03", t2=0.9, clean=True) | both("b08", t2=0.9, clean=True))
    g, lg = s["gain"], s["line_gain"]
    assert g["rule2_as_written"] and not g["rule2_strict"] and g["became_clean_flip_boards"] == ["b03"]
    assert lg["verdict"] == "no" and lg["rule"] == (
        NONE + "; rule 2 as written reads yes only through the flip board(s) b03: not settled (the strict reading, "
        "which decides, reads no)")


def test_c_a_flip_board_that_became_unclean_blocks_both_readings(tmp_path, capsys):
    v23 = both("b05", **NOT_CLEAN) | both("b08", t2=0.9, clean=True) | both("b09", t2=0.9, clean=True)
    _, _, s = verdict(tmp_path, capsys, v22={"b05": dict(CLEAN)}, v23=v23)
    g = s["gain"]
    assert g["became_unclean"] == ["b05"] and len(g["became_clean"]) == 2
    assert not g["rule2_strict"] and not g["rule2_as_written"] and s["line_gain"]["rule"] == NONE


def test_d_rule1_met_by_less_than_the_band_is_yes_with_the_label(tmp_path, capsys):
    _, _, s = verdict(tmp_path, capsys, v23=raised(0.0408), spreads={"b12": 0.05})   # +.0102; 2 SE = .0102
    g, lg = s["gain"], s["line_gain"]
    assert round(g["se_diff"], 6) == 0.005103 and g["within_band"] and g["rule1_only_decides"] and g["rule1_not_settled"]
    assert lg["verdict"] == "yes" and lg["rule"].startswith("rule 1: real mean T2 +0.0102, needed +0.0100; rule 1 not settled by these runs")


def test_e_rule1_missed_by_less_than_the_band_is_no_with_the_label(tmp_path, capsys):
    _, _, s = verdict(tmp_path, capsys, v23=raised(0.039), spreads={"b12": 0.05})   # +.00975
    lg = s["line_gain"]
    assert not s["gain"]["rules"]["1_mean_T2"] and s["gain"]["rule1_not_settled"]
    assert lg["verdict"] == "no" and lg["rule"].startswith(NONE + "; rule 1 not settled by these runs (a label only")


def test_no_label_outside_the_band_or_when_another_rule_also_decides(tmp_path, capsys):
    _, _, far = verdict(tmp_path / "far", capsys, v23=raised(0.05), spreads={"b12": 0.001})
    assert not far["gain"]["within_band"] and "not settled" not in far["line_gain"]["rule"]
    # rule 1 exactly at its margin (+.10 and +.02 over 12 boards = +.0100) counts, and rule 3 holds beside it
    _, _, s = verdict(tmp_path / "two", capsys, v23=both("b08", t2=1.0) | both("b09", t2=0.92), spreads={"b12": 0.05})
    assert s["gain"]["rules"] == {"1_mean_T2": True, "2_became_clean": False, "3_rise_010": True}
    assert s["gain"]["within_band"] and not s["gain"]["rule1_not_settled"] and "not settled" not in s["line_gain"]["rule"]


def test_f_a_composed_v22_mean_that_is_not_the_published_one_stops_before_any_v23_row(tmp_path, capsys):
    cfg = tree(tmp_path, v23=raised(0.05), published={"gain": {"use_mean_T2": 0.9650}})
    shutil.rmtree(tmp_path / "v23p1")
    shutil.rmtree(tmp_path / "v23p2")                  # proof that no v23 path is opened before the stop
    rc, printed, s = run(tmp_path, capsys, cfg)
    assert rc == 1 and s is None and printed["n_problems"] == 1 and printed["stage_reached"] == "reference"
    assert "is not the published 0.965: stop, no verdict" in printed["problems"][0]


def test_g_a_guard_fall_is_never_a_gain(tmp_path, capsys):
    _, _, s = verdict(tmp_path / "syn", capsys, v23=raised(0.05), guard={"s01": dict(t2=0.97, clean=False)})
    assert s["line_gain"]["verdict"] == "no" and "dev-v1 synthetic mean T2 fell by 0.0075, more than 0.005" in s["line_gain"]["rule"]
    _, _, s = verdict(tmp_path / "real", capsys, v23=raised(0.05), guard={"g01": dict(t2=0.93)})
    assert s["line_gain"]["verdict"] == "no" and "dev-v1 real mean T2 fell by 0.0100" in s["line_gain"]["rule"]


def test_a_guard_fall_of_exactly_the_bound_is_no_fall(tmp_path, capsys):
    _, _, s = verdict(tmp_path, capsys, v23=raised(0.05), guard={"s01": dict(t2=0.98, clean=False)})   # -.0050
    assert s["never_a_gain"]["guard_fall"] == [] and s["line_gain"]["verdict"] == "yes"


# ------------------------------------------------ points the rules text does not spell out (the note's letters)
def test_rule3_is_lost_to_a_board_below_its_threshold_in_both_rows_only(tmp_path, capsys):
    _, _, s = verdict(tmp_path / "both", capsys, v23=both("b08", t2=1.0) | both("b09", t2=0.86))
    assert s["gain"]["fall"] == ["b09"] and s["line_gain"] == {"verdict": "no", "rule": NONE, "vs": T.VS}
    _, _, s = verdict(tmp_path / "one", capsys, v23=both("b08", t2=1.0) | {("p1", "b09"): dict(t2=0.86)})
    assert s["gain"]["fall"] == [] and s["line_gain"]["verdict"] == "yes"


def test_a_one_row_board_counts_against_v23_by_its_one_row(tmp_path, capsys):
    v23 = ({("p1", "b06"): dict(NOT_CLEAN), ("p2", "b06"): None, ("p1", "b10"): dict(t2=0.8), ("p2", "b10"): None}
           | both("b08", **CLEAN) | both("b09", t2=0.9, clean=True))
    _, _, s = verdict(tmp_path, capsys, v23=v23)
    g = s["gain"]
    assert g["became_unclean"] == ["b06"] and g["fall"] == ["b10"] and g["rise_010"] == ["b08"]
    assert not g["rule2_strict"] and not g["rules"]["3_rise_010"] and s["line_gain"]["verdict"] == "no"


def test_se_takes_one_over_the_number_of_rows_on_each_side():
    e = [{"spread": 0.03, "n_runs": 2, "n_ref": 2, "ref_T2": 0.9, "use_T2": 0.9, "board": "x", "flip_board": False,
          **{k: False for k in ("became_clean", "became_unclean", "mixed_clean", "rise_010", "rise", "fall")}},
         {"spread": 0.04, "n_runs": 1, "n_ref": 1, "ref_T2": 0.9, "use_T2": 0.9, "board": "y", "flip_board": False,
          **{k: False for k in ("became_clean", "became_unclean", "mixed_clean", "rise_010", "rise", "fall")}}]
    assert T.gain(e, 0.005)["se_diff"] == pytest.approx((0.03 ** 2 * 1.0 + 0.04 ** 2 * 2.0) ** 0.5 / 2)


# ------------------------------------------------ the order of the steps, the gate, the witness, the report
def test_verdict_refuses_before_the_rules_step_and_after_a_rule_edit(tmp_path, capsys):
    cfg = tree(tmp_path, rules=False)
    rc, printed, s = run(tmp_path, capsys, cfg)
    assert rc == 1 and s is None and "rules-hash.json is missing" in printed["problems"][0]
    assert T.main(["rules", "--cfg", cfg]) == 0 and T.main(["rules", "--cfg", cfg]) == 0     # the second call: unchanged
    draft = tmp_path / "out/draft.md"
    draft.write_text(draft.read_text().replace("2 or more boards became clean", "1 or more boards became clean"))
    rc, printed, s = run(tmp_path, capsys, cfg)
    assert rc == 1 and s is None and "does not hold item 0's (d) text" in printed["problems"][0]


def test_rules_text_is_item_0_d_with_nothing_added():
    d = T.item0_d(T.default_cfg())
    assert d.startswith("(d) RUNS AND RE-RUN SET, fixed now.") and "TWO CLAUSES OF MY OWN" in d and "(e) OFF CHECK" not in d
    assert T.draft_text(d).count("```text") == 2 and "do not count towards the 2" in T.LEAD_RULING
    assert "line_gain reads the strict one" in T.LEAD_RULING
    for short in ("cat-trainer_teensy_base_pcb", "deskbot_breakout", "hm-mod-rpi-rtc"):   # the lead's short names
        assert short in T.LEAD_RULING and sum(short in full for full in T.FLIP) == 1


def test_no_v23_path_is_opened_unless_the_jobs_exit_code_reads_0(tmp_path, capsys):
    cfg = tree(tmp_path, v23=raised(0.05), extra={"job_exit_code": str(tmp_path / "exit_code")})
    hidden = tmp_path / "aside"
    for k in ("v23p1", "v23p2"):
        shutil.move(str(tmp_path / k), str(hidden / k))
    for text in (None, "1\n"):
        if text:
            (tmp_path / "exit_code").write_text(text)
        rc, printed, s = run(tmp_path, capsys, cfg)
        assert rc == 1 and s is None and printed["n_problems"] == 1 and printed["stage_reached"] == "rules"
        assert "no v23 row is opened" in printed["problems"][0]
    for k in ("v23p1", "v23p2"):
        shutil.move(str(hidden / k), str(tmp_path / k))
    (tmp_path / "exit_code").write_text("0\n")
    rc, _, s = run(tmp_path, capsys, cfg)
    assert rc == 0 and s["line_gain"]["verdict"] == "yes"


def test_check_prints_no_score_and_writes_nothing(tmp_path, capsys):
    rc, printed, s = run(tmp_path, capsys, tree(tmp_path, v23=raised(0.05)), "verdict", "--check")
    assert rc == 0 and s is None and printed == {"step": "verdict", "check": True, "problems": [], "n_problems": 0,
                                                 "stage_reached": "verdict"}


def _witness_files(tmp, tail=("--mask-clearance", "--grid-rules")):
    for run_dir, boards in (("v23p1/dev-v2", B2), ("v23p2/dev-v2", B2), ("v23p1/dev", G1)):
        for b in boards:
            p = tmp / run_dir / b / "route"
            p.mkdir(parents=True, exist_ok=True)
            (p / "cpu.json").write_text(json.dumps({"cmd": ["python", "-m", "router", "in", "out", *tail], "status": "ok"}))
    runs = [{"spec": s, "suite": sv, "status": "done", "rc": 0, "router_commit": "4e90a05", "rows": n}
            for s, sv, n in (("a.json", "dev-v2", 12), ("a.json", "dev", 6), ("b.json", "dev-v2", 12))]
    (tmp / "plan.json").write_text(json.dumps({"runs": [{"spec": r["spec"], "suite": r["suite"]} for r in runs]}))
    (tmp / "record.json").write_text(json.dumps({"evaluator": "e7", "release_commit": "fdd5eef00", "pinned": True, "runs": runs}))
    return {"witness": True, "job_record": str(tmp / "record.json"), "job_plan": str(tmp / "plan.json")}


def test_witness_and_job_record_pass_and_each_miss_stops(tmp_path, capsys):
    a, b, c, d = (tmp_path / x for x in "abcd")
    cfg = tree(a, v23=raised(0.05), extra=_witness_files(a))
    rc, _, s = run(a, capsys, cfg)
    assert rc == 0 and s["witness"]["p2"] == {"boards": 12, "cpu_files": 12, "command_misses": 0, "cpu_status_started": []}
    assert len(s["job"]["runs"]) == 3
    cfg = tree(b, v23=raised(0.05), extra=_witness_files(b))
    p = b / "v23p2/dev-v2/b04/route/cpu.json"
    p.write_text(json.dumps({"cmd": ["python", "-m", "router", "in", "out", "--mask-clearance"], "status": "ok"}))
    rc, printed, s = run(b, capsys, cfg)
    assert rc == 1 and s is None and "witness: p2: 1 board folder(s)" in printed["problems"][0]
    cfg = tree(c, v23=raised(0.05), extra=_witness_files(c))
    rec = json.loads((c / "record.json").read_text())
    rec["runs"][2] = {"spec": "b.json", "suite": "dev-v2", "status": "failed", "error": "x"}
    (c / "record.json").write_text(json.dumps(rec))
    rc, printed, s = run(c, capsys, cfg)
    assert rc == 1 and s is None and "the job record does not show" in printed["problems"][0]
    cfg = tree(d, v23=raised(0.05), extra=_witness_files(d))      # a wrapper that never finished = a censored row
    p = d / "v23p2/dev-v2/b08/route/cpu.json"
    p.write_text(json.dumps(json.loads(p.read_text()) | {"status": "started"}))
    rc, _, s = run(d, capsys, cfg)
    assert rc == 0 and s["gain"]["one_row_boards"] == ["b08"] and s["rows"]["v23"]["p2"]["censored"] == ["b08"]


def test_report_needs_the_stored_summary_and_a_reading_and_leaves_scoreboard_alone(tmp_path, capsys):
    before = (ROOT / "scoreboard/evaluated.txt").read_text()
    cfg = tree(tmp_path, v23=raised(0.05))
    assert run(tmp_path, capsys, cfg, "report")[0] == 1               # no verdict step yet
    assert run(tmp_path, capsys, cfg)[0] == 0
    rc, printed, _ = run(tmp_path, capsys, cfg, "report")
    assert rc == 1 and "reading.json holds no reading" in printed["problems"][0]
    (tmp_path / "out/reading.json").write_text(json.dumps({"cycle": "c", "reading": ["made-up"], "load": ["l"], "not_checked": ["n"]}))
    rc, printed, _ = run(tmp_path, capsys, cfg, "report")
    rep = json.loads((tmp_path / "out/report.json").read_text())
    assert rc == 0 and set(rep["line_gain"]) == {"verdict", "rule", "vs"} and rep["hidden_test"] is None
    assert rep["changed_boards"][0]["v23"][0]["fallback"] == {"before": 3, "last_batch": 2, "after": 1, "tried": 2, "added": 2}
    md = (tmp_path / "out/report.md").read_text()
    assert "- line_gain: **yes** (rule 1:" in md and "(d) RUNS AND RE-RUN SET" in md and "1. made-up" in md
    assert (tmp_path / "out/evaluated.txt").read_text() == "fr-keepout@v23 4e90a05\n"
    assert (ROOT / "scoreboard/evaluated.txt").read_text() == before
    summary(tmp_path / "v23p1/dev-v2/summary.json", "dev-v2", "dev", base(B2))      # a row moves after the verdict
    rc, printed, _ = run(tmp_path, capsys, cfg)
    assert rc == 1 and "exists and differs" in printed["problems"][0]


def test_a_made_up_tree_may_not_name_the_real_v23_rows_or_write_into_scoreboard(tmp_path):
    for bad in ({"out": str(tmp_path / "o"), "cand": dict(T.default_cfg()["cand"])},
                {"out": "scoreboard/reports/x"}, {"out": T.SCR}, {}):
        (tmp_path / "bad.json").write_text(json.dumps(bad))
        with pytest.raises(SystemExit):
            T.make_cfg(str(tmp_path / "bad.json"))
    real = T.default_cfg()
    assert real["witness"] and real["rule_a"] and real["job_exit_code"].endswith(f"{T.JOB}/exit_code")
    assert real["six"] == T.SIX and real["flip"] == T.FLIP and real["rows"] == {"dev-v2": 56, "dev-v1": 97}


def _e7_champions_block(monkeypatch, tmp_path):
    """The frozen tool reads the LIVE champions.json and wants its e7 block on top. Once a newer block is live (e9,
    pcb-it1r), hand the tool a temp file holding the e7 block found by walking "previous"; the tool stays unedited."""
    live = ROOT / "scoreboard/champions.json"
    blk = json.loads(live.read_text())
    while blk.get("evaluator") != T.RELEASE:
        blk = blk["previous"]
    e7 = tmp_path / "champions_e7.json"
    e7.write_text(json.dumps(blk))
    real_load = T.BP.load
    monkeypatch.setattr(T.BP, "load", lambda p: real_load(e7 if Path(p).resolve() == live.resolve() else p))


def test_real_reference_side_and_rule_A_with_v22s_own_rows_standing_in(tmp_path, capsys, monkeypatch):
    """Published rows only: v22's stored first rows stand in for both v23 passes and for the guard run."""
    real = T.default_cfg()
    if not (ROOT / real["ref_first"]["dev-v2"]).exists():
        pytest.skip("the stored v22 rows are not on this machine")
    _e7_champions_block(monkeypatch, tmp_path)
    cfg = {"out": str(tmp_path / "out"), "rule_a": True, "six": T.SIX, "flip": T.FLIP, "rows": real["rows"],
           "cand": {"p1": str(ROOT / real["ref_first"]["dev-v2"]), "p2": str(ROOT / real["ref_first"]["dev-v2"]),
                    "dev-v1": str(ROOT / real["ref_first"]["dev-v1"])}}
    (tmp_path / "cfg.json").write_text(json.dumps(cfg))
    assert T.main(["rules", "--cfg", str(tmp_path / "cfg.json")]) == 0
    rc, printed, s = run(tmp_path, capsys, str(tmp_path / "cfg.json"))
    assert rc == 0, printed
    g = s["gain"]
    assert g["n"] == 56 and g["ref_mean_T2"] == 0.965031 and round(g["needed"], 6) == 0.008742
    assert s["flip_boards"] == sorted(T.FLIP) and g["became_clean"] == [] and g["rise_010"] == []
    assert s["line_gain"]["verdict"] == "no" and s["line_gain"]["rule"].startswith(NONE)
    assert s["never_a_gain"]["new_T0_failures"] == [] and s["never_a_gain"]["guard_fall"] == []
    assert set(s["rule_A"]["by_suite"]) == {"dev-v2", "dev-v1"} and s["rule_A"]["overall"]


# ------------------------------------------------ the tool's own guard, unedited, on made-up tree states (pcb-sy38)
def _guard(monkeypatch, status, diff):
    asked = []

    def git(*args):
        asked.append(args)
        return status if args[0] == "status" else diff
    monkeypatch.setattr(T, "git", git)
    problems = []
    TOOLS_OWN_GUARD(problems)
    return [p for p in problems if p.startswith("eval/ ")], asked  # the two tree sentences, not what eval/ holds


def test_the_guard_passes_a_clean_tree_that_differs_in_its_own_files_only(monkeypatch):
    assert "eval/RELEASES" in T.ALLOWED_EVAL_DIFF and "eval/compare.py" not in T.ALLOWED_EVAL_DIFF
    said, asked = _guard(monkeypatch, "", "\n".join(sorted(T.ALLOWED_EVAL_DIFF)))
    assert said == []
    assert asked == [("status", "--porcelain", "--", "eval"),
                     ("diff", "--name-only", T.RELEASE_COMMIT, "HEAD", "--", "eval")]
    assert _guard(monkeypatch, "", "")[0] == []


def test_the_guard_stops_on_an_uncommitted_edit_a_file_outside_its_list_and_a_git_failure(monkeypatch):
    assert _guard(monkeypatch, " M eval/compare.py", "eval/RELEASES")[0] == ["eval/ has uncommitted changes"]
    said = _guard(monkeypatch, "", "eval/RELEASES\neval/compare.py")[0]
    assert len(said) == 1 and "beyond the 8 files" in said[0] and "eval/compare.py" in said[0]
    said = _guard(monkeypatch, "", None)[0]  # git gave nothing for the diff
    assert len(said) == 1 and "beyond the 8 files" in said[0]
