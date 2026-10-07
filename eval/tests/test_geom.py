"""eval/geom.py: pad transform, containment, lengths, outline box (checked on real demo boards)."""
import math

import pytest

from eval import geom, sexpr
from eval.canaries.make import SOURCES

BOARDS = sorted(SOURCES)


@pytest.mark.parametrize("name", BOARDS)
def test_track_ends_land_on_own_net_pads_only(name):
    """If the footprint transform or pad angles were wrong, track ends would fall on other nets' pads."""
    t = sexpr.parse_file(SOURCES[name])
    nm = geom.netmap(t)
    pads = [p for p in geom.pads(t, nm) if p.net]
    same = other = 0
    for c in geom.copper(t):
        net, lays = geom.net_of(c, nm), geom.layers_of(c)
        for x, y in geom.end_points(c):
            hits = [p for p in pads if p.contains(x, y) and any(lay == "*.Cu" or p.on_layer(lay) for lay in lays)]
            same += any(p.net == net for p in hits)
            other += any(p.net != net for p in hits)
    assert other == 0
    assert same >= 20


def test_pad_shapes():
    rect = geom.Pad("U1", "1", "A", 10, 10, 90, "rect", 2.0, 1.0, ["F.Cu"])
    assert rect.contains(10, 10.9) and not rect.contains(10.9, 10)  # rotated 90: long side along y
    oval = geom.Pad("U1", "2", "A", 0, 0, 0, "oval", 3.0, 1.0, ["*.Cu"])
    assert oval.contains(1.4, 0) and not oval.contains(1.45, 0.45) and oval.on_layer("In2.Cu")
    circ = geom.Pad("U1", "3", "A", 0, 0, 0, "circle", 2.0, 2.0, ["F.Cu"])
    assert circ.contains(0.7, 0.7) and not circ.contains(0.8, 0.8) and not circ.on_layer("B.Cu")


def test_lengths():
    seg = ["segment", ["start", "0", "0"], ["end", "3", "4"]]
    arc = ["arc", ["start", "1", "0"], ["mid", f"{math.cos(math.pi / 4)}", f"{math.sin(math.pi / 4)}"], ["end", "0", "1"]]
    big = ["arc", ["start", "1", "0"], ["mid", "-1", "0"], ["end", "0", "-1"]]  # 270 degrees through the far side
    assert geom.length(seg) == pytest.approx(5)
    assert geom.length(arc) == pytest.approx(math.pi / 2)
    assert geom.length(big) == pytest.approx(1.5 * math.pi)


def test_outline_box_fixture():
    assert geom.outline_box(sexpr.parse_file(SOURCES["ecc83-pp"])) == pytest.approx((121.285, 90.17, 173.355, 136.525))


def test_strip_copper():
    t = sexpr.parse_file(SOURCES["ecc83-pp"])
    geom.strip_copper(t)
    assert not geom.copper(t)
    assert all(sexpr.find(z, "filled_polygon") is None for z in sexpr.children(t, "zone"))
