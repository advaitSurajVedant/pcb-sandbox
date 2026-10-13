"""board_levels: a version with two rows a board (fr-keepout v23 on dev-v2) is categorised per board over both rows."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "board_levels", Path(__file__).resolve().parent.parent / "scripts" / "board_levels.py")
bl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bl)


def r(t2, clean, illegal=False):
    return {"t2": t2, "clean": clean, "illegal": illegal}


def test_two_rows_a_board():
    run1 = {"a": r(1.0, True), "b": r(1.0, True), "c": r(0.9, False), "d": r(1.0, False), "e": r(0.0, False, True)}
    run2 = {"a": r(1.0, True), "b": r(1.0, False), "c": r(0.8, False), "d": r(1.0, False), "e": r(0.0, False, True)}
    c = bl.categorize([run1, run2])
    assert c["a"]["cat"] == "clean_all" and c["a"]["runs"] == 2
    assert c["b"]["cat"] == "clean_some" and c["b"]["clean_runs"] == 1
    assert c["c"]["cat"] == "incomplete" and abs(c["c"]["t2"] - 0.85) < 1e-9
    assert c["d"]["cat"] == "complete" and c["d"]["complete_all"]
    assert c["e"]["cat"] == "illegal"


def test_v23_registered_with_two_summaries_on_dev_v2():
    srcs = bl.E7["dev-v2"]["fr-keepout v23"]
    assert [k for k, _ in srcs] == ["summary", "summary"]
    assert len(bl.E7["dev-v1"]["fr-keepout v23"]) == 1
