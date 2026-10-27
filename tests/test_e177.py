from router.fr_keepout import e177

DSN = '(pcb x\n  (structure\n    (via "Via[0-1]_600.0:300.0_um")\n  )\n  (wiring\n  )\n)\n'


def _bi(pads, tracks=()):
    return {"pads": pads, "vias": [], "tracks": list(tracks), "bbox": [0, 0, 50, 50], "layers": ["F.Cu", "B.Cu"]}


def test_mode_off_by_default(monkeypatch):
    monkeypatch.delenv("PCB_E177", raising=False)
    assert e177.mode() == ""
    assert e177.apply(DSN, "nofile.kicad_pcb", 0.2) == (DSN, {})


def test_via_laid_clear_of_other_nets():
    # pad A (net 1) at (10,10), a foreign pad (net 2) 1 mm to its right: the via must not sit on the right side
    pads = [[10, 10, 0.8, 0.8, "1", "rect", 1, 1, 0], [11, 10, 0.8, 0.8, "1", "rect", 1, 2, 0]]
    ch = [{"net": "N1", "a": (10, 10), "b": (30, 30), "score": 1.0, "netid": 1}]
    t2, st = e177.lay(DSN, _bi(pads), ch, 0.2)
    assert st["placed"] == 1 and "(via Via[0-1]_600.0:300.0_um" in t2 and t2.count("(type protect)") == 1
    x, y = st["vias"][0]["at"]
    assert max(abs(x - 11) - 0.4, abs(y - 10) - 0.4, 0) >= 0.3 + 0.254 - 1e-9 or ((x - 11) ** 2 + (y - 10) ** 2) ** .5 >= 0.55


def test_no_spot_is_counted():
    pads = [[10, 10, 0.8, 0.8, "1", "rect", 1, 1, 0]]
    bi = _bi(pads)
    bi["bbox"] = [9.9, 9.9, 10.1, 10.1]          # edge walls it in
    t2, st = e177.lay(DSN, bi, [{"net": "N1", "a": (10, 10), "b": (30, 30), "score": 1.0, "netid": 1}], 0.2)
    assert st["placed"] == 0 and st["no_spot"] == 1 and t2 == DSN
