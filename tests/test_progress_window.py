import time

from router.fr_keepout import fallback, reroute, ripup, shares


def _reset():
    shares.WINDOW = shares.ENABLED = False
    reroute.PROGRESS_LOOP = fallback.PROGRESS_LOOP = ripup.PROGRESS_LOOP = False


def test_window_size_and_stall():
    try:
        assert shares.apply_window(1000.0)["window_s"] == 60.0    # floor
        assert shares.apply_window(4956.0)["window_s"] == 99.1    # 2 % of the budget
        now = time.monotonic()
        assert not shares.stalled(now - 50) and shares.stalled(now - 120)
    finally:
        _reset()
    assert not shares.stalled(time.monotonic() - 10000)           # off: never stalls


def test_ripup_more_follows_window():
    info = {"attempts": [], "kept": 0}
    assert ripup._more(info, set(range(9)), 6) is False           # off: v40 target count
    try:
        shares.apply_window(1000.0)
        assert ripup._more(info, set(range(9)), 6, reset=True) is True
        info["_tg"] -= 100
        assert ripup._more(info, set(), 6) is False               # 100 s without a kept try
        info["kept"] = 1
        assert ripup._more(info, set(), 6) is True                # a kept try restarts the window
    finally:
        _reset()
