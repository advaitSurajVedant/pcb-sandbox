"""pcb-sw8s: the class rule on made-up rows (scripts/fb_reach_classify.py)."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("fbc", Path(__file__).resolve().parents[1] / "scripts/fb_reach_classify.py")
fbc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fbc)

BEFORE = [0, 3, 10]  # record order: (shorts, unconnected, errors)


def rows(adds, after=(0, 10, 3)):  # after: [shorts, errors, unconnected]
    return [{"added": a, "after": list(after)} for a in adds]


def test_same():
    assert fbc.classify(rows([1, 1, 0, 0, 0]), rows([1, 0, 1, 0, 0]), BEFORE) == "SAME"


def test_reach():
    assert fbc.classify(rows([0] * 5), rows([1, 1, 1, 1, 1]), BEFORE) == "REACH"


def test_harm_fewer_added():
    assert fbc.classify(rows([2, 2, 2, 2, 2]), rows([2, 2, 2, 2, 1]), BEFORE) == "HARM"


def test_harm_more_errors_island_only():
    isl = rows([1] * 4) + rows([1], after=(0, 11, 2))
    assert fbc.classify(rows([1] * 5), isl, BEFORE) == "HARM"


def test_more_errors_both_sides_is_not_harm():
    bad = (0, 11, 2)
    assert fbc.classify(rows([1] * 5, bad), rows([1] * 5, bad), BEFORE) == "SAME"


def test_more_shorts_island_only_beats_reach():
    isl = rows([2] * 5, after=(1, 10, 1))
    assert fbc.classify(rows([1] * 5), isl, BEFORE) == "HARM"
