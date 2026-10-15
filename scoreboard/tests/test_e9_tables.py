"""scoreboard/tools/e9_tables.py on made-up rows only (pcb-mrxc step 4)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import e9_tables as T  # noqa: E402

MAN = {"bands": {"small": 2, "medium": 1, "large": 1},
       "boards": [{"id": "a", "band": "small"}, {"id": "b", "band": "small"}, {"id": "c", "band": "medium"},
                  {"id": "d", "band": "large"}]}


def row(board, t2, clean, t3=0, t3_all=None, status="ok", flags=(), layout=None, **kw):
    det = {"layout": {"version": layout}} if layout else {}
    return {"board": board, "status": status, **kw,
            "tiers": {"T2_legal_completion": t2, "clean_pass": clean, "T3_drc_errors": t3,
                      "T3_all": t3 if t3_all is None else t3_all, "flags": list(flags), "detail": det}}


LAY = {"side_by_side": 0.2, "wasted_mm2": 1.0, "via_spots": 4, "area_per_join_mm2": 2.0}
DEV = [row("a", 1.0, True, layout=LAY), row("b", None, False, t3=None, status="timeout"),
       row("c", 0.5, False, t3=7, t3_all=9, flags=["cap"]), row("d", 1.0, True, layout={**LAY, "via_spots": 6})]


def test_dev_tally():
    t = T.tally("dev", DEV, MAN)
    assert t["clean"] == 2 and t["bands"]["small"] == {"n": 2, "clean": 1, "mean_T2": 0.5}
    assert t["bands"]["large"]["clean"] == 1 and t["bands"]["medium"]["clean"] == 0
    assert t["mean_T2"] == round(2.5 / 4, 6) and t["mean_T2_uncensored"] == round(2.5 / 3, 6)
    assert t["censored"] == ["b"] and t["T2_none"] == ["b"] and t["T3_unmeasured"] == ["b"]
    assert t["counted_errors"] == 7 and t["T3_all"] == 9 and t["cap_flagged"] == ["c"]
    assert t["layout_clean"]["n"] == 2 and t["layout_clean"]["via_spots"] == 5.0


def test_board_set_problems():
    assert T.tally("dev", DEV[:3], MAN)["problems"]
    assert T.tally("dev", DEV + [DEV[0]], MAN)["problems"]
    assert T.tally("dev", DEV + [row("z", 1.0, True)], MAN)["problems"]


def test_place_needs_p0_and_skips():
    rows = [row("a", 1.0, True, P0_ok=False), row("b", 1.0, True, P0_ok=True),
            row("c", 0.0, False, P0_ok=True, router={"status": "timeout"})]
    t = T.tally("place", rows, MAN, skipped=["d"])
    assert t["clean"] == 1 and t["P0_fails"] == ["a"] and t["censored"] == ["c"]
    assert t["skipped_no_free_part"] == ["d"] and t["bands"]["large"]["n"] == 0
    assert T.tally("place", rows, MAN)["problems"]  # d unscored and not skipped


def test_markdown_lines():
    runs = [{"run": "x", "table": T.tally("dev", DEV, MAN)}]
    md = T.markdown("s", runs, MAN)
    assert "| x | 1 | 0 | 1 | 2 of 4 | 0.6250 |" in md and "| x | 2 | 0.2000 | 1.0000 | 5.0000 | 2.0000 |" in md
