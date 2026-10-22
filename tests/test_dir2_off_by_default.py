"""pcb-48oi: the second-pass direction/bend price switch is off by default and adds no Freerouting argument."""
from router.fr_keepout import __main__ as m, reroute


def test_off_by_default():
    assert m.DIR2_ARGS == []
    assert not any("direction" in x or "bend" in x for x in reroute.EXTRA_FR_ARGS)
