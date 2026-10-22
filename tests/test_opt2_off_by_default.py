"""pcb-n9um: the second-pass optimizer switch is off by default and adds no Freerouting argument."""
from router.fr_keepout import __main__ as m, reroute


def test_off_by_default():
    assert m.OPT2_THR is None
    assert not any("optimizer" in x for x in reroute.EXTRA_FR_ARGS)
