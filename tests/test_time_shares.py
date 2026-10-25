from router.fr_keepout import fallback, reroute, ripup, shares


def test_shares_scale_with_budget_and_keep_old_floor():
    old = (reroute.MAX_FR_S, fallback.PER_CONN_S, ripup.TRY_S, ripup.FR_TRY_S)
    try:
        out = shares.apply(5000.0)
        assert out["reroute.MAX_FR_S"] == 2000.0 and out["fallback.PER_CONN_S"] == round(40 / 300 * 5000, 1)
        shares.apply(100.0)
        assert reroute.MAX_FR_S == 120.0 and fallback.PER_CONN_S == 40.0
    finally:
        reroute.MAX_FR_S, fallback.PER_CONN_S, ripup.TRY_S, ripup.FR_TRY_S = old
        reroute.PROGRESS_LOOP = fallback.PROGRESS_LOOP = ripup.PROGRESS_LOOP = False
        shares.ENABLED = False


def test_recent_kept():
    assert not ripup._recent_kept({"attempts": [{}, {"tries": [{}]}]})
    assert ripup._recent_kept({"attempts": [{}, {"tries": [{"kept": True}]}]})
    assert ripup._recent_kept({"attempts": [{"kept": True}, {}]})
