from router.fr_keepout import __main__ as m


def test_count_vias_and_off_by_default(tmp_path):
    p = tmp_path / "b.kicad_pcb"
    p.write_text("(kicad_pcb (via (at 1 1)) (via (at 2 2)) (segment) (footprint viaduct))")
    assert m._count_vias(p) == 2
    info = {}
    m._via2(info, p, p, 0.0, 100.0, 0)  # VIA2_COST == 0: nothing happens
    assert info == {}


def test_gate_accepts_designer_own_errors():
    assert m._via2_ok((0, 0, 84))
    assert not m._via2_ok((1, 0, 0))
    assert not m._via2_ok((0, 1, 0))


def test_keep_drops_second_with_more_errors():
    assert m._via2_keep((0, 0, 5), (0, 0, 5))
    assert m._via2_keep((0, 0, 5), (0, 0, 2))
    assert not m._via2_keep((0, 0, 5), (0, 0, 6))
    assert not m._via2_keep((0, 0, 0), (0, 1, 0))
