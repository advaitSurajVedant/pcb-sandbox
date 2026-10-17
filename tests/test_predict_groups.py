import json
from pathlib import Path

from router.fr_keepout.groups import find_groups
from router.learn.predict_groups import predict_groups

DATA = Path(__file__).parent / "data" / "gm_conns_nunchuk.json"


def _conns():
    return json.loads(DATA.read_text())


def test_same_structure_as_find_groups():
    conns = _conns()
    ref = find_groups(conns, 0.4)
    got = predict_groups(conns, 0.4)
    assert got, "model finds at least one bundle on this board"
    assert set(got[0]) == set(ref[0]) == {"conns", "nets", "dir"}
    ids = {c["id"] for c in conns}
    for g in got:
        assert set(g["conns"]) <= ids and len(g["conns"]) <= 24 and len(g["nets"]) >= 2
        assert abs(g["dir"][0] ** 2 + g["dir"][1] ** 2 - 1) < 1e-6
    assert [len(g["conns"]) for g in got] == sorted((len(g["conns"]) for g in got), reverse=True)


def test_deterministic_and_lane_cap():
    conns = _conns()
    assert predict_groups(conns, 0.4) == predict_groups(conns, 0.4)
    capped = predict_groups(conns, 0.4, threshold=0.05, max_lanes=3)
    assert all(len(g["conns"]) <= 3 for g in capped)


def test_empty():
    assert predict_groups([], 0.4) == []
