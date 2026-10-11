import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parent.parent / "scripts/pool_open_stage.py"
_s = importlib.util.spec_from_file_location("pool_open_stage", _p)
m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m)


def rec(**k):
    r = {"open": 5, "wall_s": 70.0, "fr_stop": "NONE", "fr_unconnected": 5, "deleted_items": 0}
    r.update(k)
    return r


def test_every_stage_word_is_emitted():
    got = {
        m.classify(rec(fr_unconnected=None))[0],
        m.classify(rec(fr_stop="LIMIT"))[0],
        m.classify(rec(wall_s=262.0, fr_stop="OWN"))[0],
        m.classify(rec(fr_stop="OWN", fr_unconnected=7))[0],
        m.classify(rec(fr_unconnected=0))[0],
        m.classify(rec())[0],
    }
    assert got == set(m.STAGES)


def test_budget_wins_over_deleted_and_records_it():
    stage, note = m.classify(rec(fr_stop="LIMIT", fr_unconnected=0, deleted_items=9))
    assert stage == "BUDGET" and "9" in note


def test_not_read_names_field():
    assert m.classify(rec(open=None)) == ("NOT READ", "missing open")


def test_fr_stop_patterns():
    assert m.fr_stop("Auto-routing stage completed with timeout: started") == "LIMIT"
    assert m.fr_stop("The router's best score (6.9) has not improved by more than 0.5 points since pass #10") == "OWN"
    assert m.fr_stop("Auto-routing stage completed: final score") == "NONE"
    assert m.fr_stop(None) is None


def test_final_open_order_and_deleted():
    info = {"reroute": {"after": [0, 12, 0]}, "fallback": {"after": [0, 3, 1], "tried": 4, "added": 2},
            "legalize": {"deleted": 5}, "starved": {"deleted": 2}}
    assert m.final_open(info) == (3, "fallback.after")
    assert m.final_open({"reroute": {"after": [0, 12, 0]}}) == (12, "reroute.after")
    assert m.final_open({"reroute": {"skipped": "x"}}) == (None, "")
    assert m.deleted_items(info) == 7


def test_reading_words():
    assert m.reading(3, 2, "INCOMPLETE", True) == "ROUTER-BOUND"
    assert m.reading(3, 2, "COMPLETE", True) == "PLACEMENT-BOUND"
    assert m.reading(3, 0, "COMPLETE", True) == "UNSEPARATED"
    assert m.reading(3, 2, "NO RECORD", True) == "UNSEPARATED"
    assert m.reading(3, 2, "COMPLETE", False) == "UNSEPARATED"
