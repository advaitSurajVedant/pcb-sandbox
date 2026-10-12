import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import m8_lib as L  # noqa: E402


def _log(start, passes):
    out = ["2026-10-11 22:00:%06.3f INFO x Auto-routing stage started on board 'a' for 9 unrouted items." % start]
    for s, u in passes:
        sec = start + s
        out.append("2026-10-11 22:%02d:%06.3f INFO x Auto-routing pass #1 on board 'b' was completed in 1 seconds "
                   "with score 1.0 (%d unrouted and 0 violations), using 1 CPU seconds" % (int(sec // 60), sec % 60, u))
    return out


def test_u_at():
    ps = L.parse_log(_log(10.0, [(5, 40), (29.9, 30), (30.0, 25), (61, 20), (95, 10)]))
    assert [round(s) for s, _ in ps] == [5, 30, 30, 61, 95]
    assert L.u_at(ps, 30) == 25      # a pass ending exactly at t counts
    assert L.u_at(ps, 60) == 25
    assert L.u_at(ps, 90) == 20
    assert L.u_at(ps, 120) == 10
    assert L.u_at(ps, 2) is None
    assert L.parse_log(["no start"]) is None


def test_early_class():
    assert L.early_class([5, 6], [7, 9]) == "HOLDS"
    assert L.early_class([8, 9], [5, 7]) == "REVERSED"
    assert L.early_class([7, 7], [7, 9]) == "OVERLAP"
    assert L.early_class([5, None], [7, 9]) == "OUT"


def test_word_a():
    final = {"a%d" % i: "HOLDS" for i in range(6)}
    final["g"] = "OVERLAP"
    ok = {"a%d" % i: "HOLDS" for i in range(5)}
    ok["a5"] = "OVERLAP"
    early = {30: dict(ok, a4="OVERLAP"), 60: ok, 90: ok, 120: ok}   # 4 / 5 / 5 / 5
    w, t, agree, _ = L.word_a(final, early)
    assert (w, t) == ("EARLY-RANKS", 60) and agree[30] == 4
    rev = dict(ok, g="REVERSED")                                  # an early REVERSED blocks t = 60
    w, t, _, r = L.word_a(final, {30: rev, 60: rev, 90: ok, 120: ok})
    assert (w, t) == ("EARLY-RANKS", 90) and r[60] == 1
    four = dict(ok, a4="OVERLAP")
    assert L.word_a(final, {t_: four for t_ in L.T_LIST})[0] == "EARLY-LEANS"
    three = dict(four, a3="OVERLAP")
    assert L.word_a(final, {t_: three for t_ in L.T_LIST})[0] == "NOT-EARLY"


def test_xclass_and_word_b():
    assert L.xclass([1, 2], [3, 4]) == "X-HOLDS"
    assert L.xclass([5, 6], [3, 4]) == "X-REVERSED"
    assert L.xclass([3, 6], [3, 4]) == "OVERLAP"
    assert L.xclass([3], [3, 4]) == "OUT"
    H, R, O = "X-HOLDS", "X-REVERSED", "OVERLAP"
    assert L.word_b([H] * 4 + [O] * 3)[0] == "MARGIN-ROOM"
    assert L.word_b([H] * 3 + [R] * 2 + [O] * 2)[0] == "BY-BOARD"
    assert L.word_b([H] * 2 + [R] * 2 + [O] * 3)[0] == "BY-BOARD"
    assert L.word_b([H] * 3 + [R] + [O] * 3)[0] == "MARGIN-LEAN"
    assert L.word_b([H] * 3 + [O] * 4)[0] == "MARGIN-LEAN"
    assert L.word_b([H] * 2 + [R] + [O] * 4)[0] == "NO-ROOM"
    assert L.word_b([H] * 5 + ["OUT"] * 2)[0] == "MARGIN-ROOM"
    assert L.word_b([H] * 4 + ["OUT"] * 3)[0] == "NOT MEASURED"
