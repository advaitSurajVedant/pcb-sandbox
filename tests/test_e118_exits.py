"""E118 exit finder: a pad boxed in by a pad row reaches open room only through a gap found at a fine step."""
from router.bundle_core import exits, model, stubs


def _ck(obstacles):
    d = {"width": 0.2, "clearance": 0.2, "obstacles": obstacles, "keepouts": [], "edges": [], "bbox": (0, 0, 30, 30),
         "netcls": {}}
    ck = model.Checker(d)
    return ck, stubs.Index(ck)


def test_open_pad_is_not_sealed():
    ck, ix = _ck([((14.9, 14.9, 15.1, 15.1), ("F.Cu",))])
    assert exits.region(ck, ix, "F.Cu", "n", (15, 15), ((15, 15),), 0.4) >= exits.SEALED


def test_boxed_pad_sealed_then_fine_exit():
    # pad at (15,15) walled left/right/top by foreign pads, a 0.9 mm gap at the bottom between two bars
    walls = [((14.0, 14.0, 16.0, 14.3), ("F.Cu",)), ((13.9, 14.0, 14.2, 16.0), ("F.Cu",)), ((15.8, 14.0, 16.1, 16.0), ("F.Cu",)),
             ((13.9, 16.0, 14.6, 16.3), ("F.Cu",)), ((15.4, 16.0, 16.1, 16.3), ("F.Cu",)), ((14.9, 14.9, 15.1, 15.1), ("F.Cu",))]
    ck, ix = _ck(walls)
    ex = ((15, 15),)
    got = list(exits.fine_goals(ck, ix, "F.Cu", "n", (15, 15), ex, 0.4))
    assert got, "a fine-step exit through the bottom gap exists"
    path, E = got[0]
    assert len(path) - 1 <= exits.MAXSEG and ck.violations(path, "F.Cu", "n", exempt=ex) == 0
    assert exits.region(ck, ix, "F.Cu", "n", E, ex, 0.4) >= exits.SEALED
