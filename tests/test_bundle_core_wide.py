from router.bundle_core import model, ribbons, stubs


def _conns():
    # two pin rows 3 mm apart in x at both ends: not strict-related at 4 pitches (0.4 mm * 4), related at 4 mm
    out = []
    for i in range(3):
        out.append({"id": i, "net": "n%d" % i, "a": (0.0, i * 0.5), "b": (30.0, i * 0.5)})
    for i in range(3):
        out.append({"id": 10 + i, "net": "m%d" % i, "a": (0.0, 20 + i * 0.5), "b": (30.0, 20 + i * 0.5 + 3.0 * i)})
    return out


def test_wide_is_off_by_default_and_changes_only_leftovers():
    d = {"conns": _conns()}
    ribbons.WIDE = False
    base = ribbons.find_ribbons(d, 0.4)
    ribbons.WIDE = True
    try:
        wide = ribbons.find_ribbons(d, 0.4)
    finally:
        ribbons.WIDE = False
    assert wide[:len(base)] == base  # strict ribbons come first and unchanged
    used = {c for g in base for c in g["conns"]}
    assert all(not (set(g["conns"]) & used) for g in wide[len(base):])


def test_failed_search_says_cap_or_room():
    d = {"width": 0.2, "clearance": 0.2, "netcls": {}, "obstacles": [((9.0, 0.0, 9.4, 20.0), None)],
         "keepouts": [], "edges": [], "bbox": (0, 0, 20, 20)}
    ck = model.Checker(d)
    ix = stubs.Index(ck)
    P, Q = (3.0, 5.0), (15.0, 5.0)
    assert stubs.stub(ck, ix, "F.Cu", "A", P, Q, (P, Q), max_exp=20) is None
    assert stubs.LAST_CAP[0] is True
