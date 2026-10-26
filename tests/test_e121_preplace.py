"""E121: switch is default off; preplace returns nothing without a via size."""
from router.bundle_core import vip


def test_default_off():
    assert vip.ON121 is False


def test_no_via_size():
    assert vip.preplace(None, None, {}, [], lambda n: ("F.Cu",), []) == {}
