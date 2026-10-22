"""scoreboard/tools/e10_tables.py on made-up rows only (pcb-u6kj)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import e10_tables as T  # noqa: E402

MAN = {"bands": {"small": 2, "medium": 1, "large": 1},
       "boards": [{"id": "a", "band": "small"}, {"id": "b", "band": "small"}, {"id": "c", "band": "medium"},
                  {"id": "d", "band": "large"}]}


def row(board, t2, clean, t0=True, t1=0, t3=0, status="ok", joins=(10, 10), types=None):
    det = {"required_joins": {"all": joins[0], "made": joins[1]}, "counted_types": types or {}}
    return {"board": board, "status": status,
            "tiers": {"T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2, "clean_pass": clean,
                      "T3_drc_errors": t3, "T3_all": t3, "flags": [], "detail": det, "T5_runtime_s": 12.0}}


E10 = [row("a", 1.0, True), row("b", 0.9, False, joins=(10, 9)),
       row("c", 1.0, False, t3=3, types={"track_width": 3}), row("d", 0.5, False, t0=False, t1=2, t3=None)]


def test_t0_t1():
    x = T.t0_t1(E10)
    assert x["T0_fails"] == ["d"] and x["T1_boards"] == ["d"] and x["T1_unmeasured"] == []
    assert T.t0_t1([row("a", 1.0, True, t1=None)])["T1_unmeasured"] == ["a"]


def test_lost_vs_e9_needs_every_run():
    r1 = [row(b, 1.0, True) for b in "abcd"]
    r2 = [row("a", 1.0, True), row("b", 1.0, True), row("c", 0.9, False), row("d", 1.0, True)]
    lv = T.lost_vs_e9("dev", E10, [("r1", r1, "s1"), ("r2", r2, "s2")])
    assert lv["e9_clean_every_run"] == 3  # a, b, d
    assert [f["board"] for f in lv["lost"]] == ["b", "d"]  # c was not clean in r2: not lost
    assert lv["lost"][0]["opens"] == 1 and lv["gained"] == []
    f = T.facts(E10[2])
    assert f["counted_types"] == {"track_width": 3} and f["opens"] == 0
    assert "track_width 3" in T.line(f)


def test_identity_wants_e10_meta():
    _, probs = T.check_identity("dev", {"evaluator": "e9", "suite": "dev-v2-rs2"}, "dev-v2-rs2", "HEAD")
    assert any("meta evaluator e9" in p for p in probs)
    _, probs = T.check_identity("place", {}, "place-v2-rs2", None)
    assert any("no tree" in p for p in probs)


def test_markdown_lists_lost():
    run = {"run": "x", "table": T.tally("dev", E10, MAN), "t0_t1": T.t0_t1(E10),
           "lost_vs_e9": T.lost_vs_e9("dev", E10, [("r1", [row(b, 1.0, True) for b in "abcd"], "s")])}
    md = T.markdown("dev-v2-rs2", [run], MAN)
    assert "| x | 1 | 0 | 0 | 1 of 4 | 1 | 1 |" in md and "- c: status ok" in md and "but not clean here: 3" in md
