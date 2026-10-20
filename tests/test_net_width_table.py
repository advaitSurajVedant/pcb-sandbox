import sys

sys.path.insert(0, "scripts")
import net_width_table as n  # noqa: E402


def test_wmedian_weighted():
    assert n.wmedian([(0.2, 1.0), (0.5, 10.0)]) == 0.5
    assert n.wmedian([(0.2, 6.0), (0.5, 4.0)]) == 0.2
    assert n.wmedian([]) is None


def test_flag_wide_ab():
    assert n.flag_wide(0.5, 0.25, 0.25) == "B"
    assert n.flag_wide(0.6, 0.4, 0.25) == "A"
    assert n.flag_wide(0.3, 0.25, 0.25) is None  # under 1.5x
    assert n.flag_wide(0.25, 0.1, 0.1) is None  # under 0.3 mm


def test_below_class():
    assert n.below_class(0.2, 0.25)
    assert not n.below_class(0.2496, 0.25)
    assert not n.below_class(None, 0.25)


def test_net_class_patterns():
    p = [{"pattern": "/V*", "netclass": "Power"}, {"pattern": "GND", "netclass": "Gnd"}]
    assert n.net_class("GND", p) == "Gnd" and n.net_class("/VIN", p) == "Power" and n.net_class("x", p) == "Default"
