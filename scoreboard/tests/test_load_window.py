"""scoreboard/tools/load_window.py (pcb-pfo, LOAD WINDOW): the interval rule on made-up folders with set file
times. No stored run is opened here."""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import load_window as lw  # noqa: E402


def t(hms):
    return datetime.strptime("2026-10-10T" + hms, lw.FMT).timestamp()


def put(run, board, rel, hms):
    p = run / board / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("x")
    os.utime(p, (t(hms), t(hms)))


def make_run(tmp_path):
    run = tmp_path / "run"
    put(run, "a", "s0/input", "03:00:00")
    put(run, "a", "s0/cpu.json", "03:10:00")
    put(run, "b", "s0/input", "03:11:00")        # a is scored by the evaluator 03:10 to 03:11
    put(run, "b", "s0/fr/deep/board.ses", "03:16:00")
    put(run, "c", "s0/input", "03:17:00")
    put(run, "c", "s0/cpu.json", "03:32:00")
    put(run, "d", "s0/input", "03:34:00")        # starts after the window, but c's scoring is inside it
    put(run, "d", "s0/cpu.json", "03:40:00")
    put(run, "e", "s0/input", "03:41:00")
    put(run, "e", "s0/cpu.json", "03:45:00")
    (run / "results.jsonl").write_text("never read")
    (run / "empty").mkdir()
    return run


W = ("03:15:00", "03:33:00")


def test_intervals_and_flags(tmp_path):
    res = lw.window_list(make_run(tmp_path), t(W[0]), t(W[1]), ["a", "b", "c", "d", "e", "f"])
    rows = {b["board"]: b for b in res["boards"]}
    assert [b["board"] for b in res["boards"]] == ["a", "b", "c", "d", "e"]
    assert rows["a"]["start"].endswith("03:00:00") and rows["a"]["end"].endswith("03:10:00")
    assert rows["b"]["start"].endswith("03:10:00") and rows["b"]["end"].endswith("03:16:00")   # newest is nested
    assert res["window_boards"] == ["b", "c", "d"]
    assert rows["d"]["window"] and not rows["d"]["own_window"]
    assert res["differs_from_own_window"] == ["d"]
    assert res["closed"] is True                      # e starts at 03:40, after the window
    assert res["order_ok"] is True and res["not_started"] == ["f"] and res["suite_boards"] == 6
    assert res["folders"] == 5 and res["folders_without_files"] == ["empty"]


def test_window_ends_are_inclusive_and_not_closed(tmp_path):
    run = tmp_path / "run"
    put(run, "a", "x", "03:00:00")
    put(run, "a", "y", "03:15:00")
    put(run, "b", "x", "03:33:00")
    put(run, "b", "y", "03:50:00")
    res = lw.window_list(run, t(W[0]), t(W[1]))
    assert res["window_boards"] == ["a", "b"]
    assert res["closed"] is False                     # no board starts after 03:33:00 yet
    assert "order_ok" not in res


def test_order_against_manifest(tmp_path):
    res = lw.window_list(make_run(tmp_path), t(W[0]), t(W[1]), ["b", "a", "c", "d", "e"])
    assert res["order_ok"] is False


def test_written_once_then_check(tmp_path, capsys):
    run = make_run(tmp_path)
    out = tmp_path / "w.json"
    args = ["--run-dir", str(run), "--window", "2026-10-10T" + W[0], "2026-10-10T" + W[1], "--out", str(out)]
    assert lw.main(args) == 0
    stored = json.loads(out.read_text())
    assert stored["window_boards"] == ["b", "c", "d"] and stored["made_at"]
    assert lw.main(args) == 2                         # the list is fixed
    assert json.loads(out.read_text()) == stored
    put(run, "f", "s0/cpu.json", "03:55:00")          # a later board changes nothing in the window
    assert lw.main(args + ["--check"]) == 0
    put(run, "c", "s0/late", "03:36:00")              # a window board's folder written again
    assert lw.main(args + ["--check"]) == 1
    lines = [json.loads(x) for x in capsys.readouterr().out.strip().splitlines()]
    assert lines[2]["check"] == "same" and lines[3]["check"] == "DIFFERENT"
