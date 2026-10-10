"""Load window section of scoreboard/tools/noise_e6.py (pcb-y6d): which boards, counts a to d, the reading."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TITLE = "## Load window inside aa2"


@pytest.fixture()
def m(monkeypatch):
    spec = importlib.util.spec_from_file_location("_noise_e6_lw", ROOT / "scoreboard/tools/noise_e6.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "RUN_IDS", ["r1", "r2", "r3"])
    return mod


def make(t2, start=None, end=None, runtime=None):
    """A noise-file dict with 3 runs; start/end = run 2's 1-minute load per board (1.0 where not named)."""
    start, end, runtime, boards = start or {}, end or {}, runtime or {}, {}
    for i, name in enumerate(sorted(t2)):
        rt = runtime.get(name, [20.0, 20.0, 20.0])
        boards[name] = {"group": "real", "T2_by_run": t2[name], "clean_by_run": [x == 1.0 for x in t2[name]],
                        "runtime_s_by_run": rt, "wall_s_by_run": rt, "cpu_s_by_run": [30.0, 30.0, 30.0],
                        "started_by_run": [f"2026-01-01T00:0{i}:00"] * 3,
                        "load1_start_by_run": [1.0, start.get(name, 1.0), 1.0],
                        "load1_end_by_run": [1.0, end.get(name, 1.0), 1.0]}
    return {"n_runs": 3, "boards": boards, "budget": {"wall_s_per_board": 300},
            "groups": {"real": {"se_diff": 0.0, "noise_floor": 0.005}}}


def counters(left):
    def fake(run_id, folder, board):
        return {"reroute_rounds": 3, "left_before_cleanup": left[run_id], "total_s": 270.0, "end_left_s": 5.0}
    return fake


def test_selection_counts_and_reading_d(m, monkeypatch):
    d = make({"a": [1.0, 1.0, 1.0], "b": [0.9, 0.8, 0.9], "c": [1.0, 1.0, 0.5], "e": [0.9, 0.9, 0.9]},
             start={"a": 7.0, "c": 6.0, "e": 50.0}, end={"b": 6.5}, runtime={"e": [280.0, 295.0, 280.0]})
    monkeypatch.setattr(m, "log_counters", counters({"r1": 2, "r2": 5, "r3": 2}))
    x = m.load_window(d, "dev-v2")
    assert [e["board"] for e in x["boards"]] == ["a", "b", "e"]          # c is at 6.0, not above it
    assert (x["n_boards"], x["n_by_start_value_alone"]) == (3, 2)
    assert x["a_run_alone_differs_count"] == [0, 1, 0] and x["a_boards_by_run"][1] == ["b"]
    assert x["b_mean_T2_by_run"] == [0.933333, 0.9, 0.933333]
    assert x["c_within_near_budget"] == ["e"] and x["c_wider"] == ["e"]
    assert x["c_less_work_by_run"]["e"] == [False, True, False]
    assert x["d_se_diff_without_window_run"] == 0.125                    # only c moves between runs 1 and 3
    assert x["d_floor_without_window_run"] == 0.3125
    assert x["tests"] == {"a": False, "b": False, "c": False} and x["reading"] == "D"
    d["load_window"] = x
    text = "\n".join(m.load_window_section({"dev-v2": d}))
    assert TITLE in text and "READING D" in text and "boards: b, e." in text
    assert sum(1 for ln in text.splitlines() if ln.startswith("| ") and " / " in ln and "board" not in ln) == 3
    assert "0 / 3 / 0 boards started or ended above 6 (section Load window inside aa2)." in m.load_sentence(d)


def test_reading_s_and_no_window(m, monkeypatch):
    d = make({"a": [1.0, 1.0, 1.0], "b": [0.9, 0.9, 0.8], "e": [0.9, 0.9, 0.9]}, start={"a": 7.0, "b": 9.0, "e": 50.0},
             runtime={"e": [295.0, 295.0, 295.0]})
    monkeypatch.setattr(m, "log_counters", counters({"r1": 2, "r2": 2, "r3": 2}))
    x = m.load_window(d, "dev-v2")
    assert x["a_run_alone_differs_count"] == [0, 0, 1] and x["reading"] == "S"
    assert x["reading_if_c_on_wider_list"] == "S" and x["c_router_end_s_range"] == [275.0, 275.0]
    d["load_window"] = x
    assert "READING S" in "\n".join(m.load_window_section({"dev-v2": d}))
    quiet = make({"a": [1.0, 1.0, 1.0]})
    assert m.load_window(quiet, "dev-v2") is None and m.load_window(d, "dev-v1") is None
    assert m.load_window_section({"dev-v2": quiet}) == []
    assert m.load_sentence(quiet).endswith("0 / 0 / 0 boards started or ended above 6.")


def test_less_work(m):
    def c(rounds, left):
        return [{"reroute_rounds": r, "left_before_cleanup": u} for r, u in zip(rounds, left)]
    assert m.less_work(c([3, 2, 3], [1, 1, 1]), 1) is True       # fewer rounds, not fewer connections left
    assert m.less_work(c([3, 2, 3], [2, 1, 2]), 1) is False      # fewer rounds but fewer connections left
    assert m.less_work(c([3, 3, 3], [1, 2, 1]), 1) is True       # more connections left
    assert m.less_work(c([3, 3, 3], [1, 2, 2]), 1) is False      # not more than both
    assert m.less_work(c([3, None, 3], [1, 2, 1]), 1) is None


def test_published_block_matches_the_noise_file(m):
    p, rp = ROOT / "scoreboard/noise/e6-dev-v2.json", ROOT / "scoreboard/reports/2026-10-10-e6-noise-floor.md"
    if not p.exists() or not rp.exists():
        pytest.skip("published files not here")
    d = json.loads(p.read_text())
    x = d["load_window"]
    names = [b for b, v in d["boards"].items() if v["load1_start_by_run"][1] > 6 or v["load1_end_by_run"][1] > 6]
    assert sorted(names) == sorted(e["board"] for e in x["boards"]) and x["n_boards"] == len(names)
    t = [v["T2_by_run"] for v in d["boards"].values() if v["group"] == "real"]
    assert x["d_se_diff_without_window_run"] == round(sum((r[0] - r[2]) ** 2 for r in t) ** 0.5 / len(t), 6)
    assert d["groups"]["real"]["noise_floor"] == 0.005145          # the published floor is not touched
    section = rp.read_text().split(TITLE)[1].split("## Notes")[0]
    assert f"READING {x['reading']} " in section
    assert sum(1 for ln in section.splitlines() if ln.startswith("| pcbench__")) == x["n_boards"]
    assert "\n".join(m.load_window_section({"dev-v2": d})) in "\n" + rp.read_text()
