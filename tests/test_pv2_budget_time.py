import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pv2_budget_time as m  # noqa: E402

START = "2026-10-11 09:00:00.000 INFO [x] Auto-routing stage started on board 'b' for 100 unrouted items.\n"
P = "2026-10-11 09:%02d:%02d.000 INFO [x] Auto-routing pass #%d on board 'b' was completed in 9 seconds with score 1.0 (%d unrouted and 0 violations), using 1 CPU seconds\n"
STOP = "2026-10-11 09:03:20.000 INFO [x] Auto-routing stage completed with timeout: started with 100 unrouted nets, completed in 200 seconds, final score: 1.0 (%d unrouted and 0 violations), using 1 total CPU s\n"


def log(stop=True):
    t = START
    for i, (mm, ss, u) in enumerate([(0, 30, 80), (1, 0, 70), (1, 30, 70), (2, 0, 60), (2, 30, 50), (3, 0, 40)], 1):
        t += P % (mm, ss, i, u)
    return t + (STOP % 40 if stop else "")


def test_reader_values():
    rd = m.read_log(log())
    assert rd["u_start"] == 100 and rd["t_stop"] == 200 and rd["u_stop"] == 40 and rd["stop"] == "LIMIT"
    assert m.u_at(rd, 60) == 70 and m.u_at(rd, 120) == 60 and m.u_at(rd, 10) == 100
    c = m.route_cols(rd)
    assert c["late120"] == m.u_at(rd, 80) - 40 == 30 and c["late60"] == 20 and c["passes"] == 6
    assert c["t_last_drop"] == 180.0


def test_missing_stop_line_fails():
    with pytest.raises(ValueError):
        m.read_log(log(stop=False))


def test_own_stop_and_no_start():
    own = log(False) + "2026-10-11 09:03:10.000 INFO [x] The router's best score (1.0) has not improved by more than 0.5 points since pass #4. Stopping the auto-router after 6 passes (38 items still unconnected).\n"
    assert m.read_log(own)["stop"] == "OWN"
    with pytest.raises(ValueError):
        m.read_log(log().replace("stage started", "stage begun"))


def test_proj_and_word():
    assert m.proj("BUDGET", 200, 30, 100, 200, 120) == pytest.approx(min(100, 60) / 200 / 35)
    assert m.proj("FR-STOP", 200, 30, 100, 200) == 0 and m.proj("BUDGET", 150, 30, 100, 200) == 0
    assert m.proj("BUDGET", 200, -5, 100, 200) == 0
    assert m.word(0.0100, 0) == "TIME-BOUND" and m.word(0.0099, 0) == "NOT-TIME-BOUND"
    assert m.word(0.02, 0.06) == "NOT MEASURED"
