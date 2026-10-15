import pytest

pytest.importorskip("pcbnew")  # KiCad python only in system python3
from router.learn import label_boards as lb


def test_uf_groups():
    u = lb.UF()
    u.u("a", "b")
    u.u("b", "c")
    assert u.f("a") == u.f("c")
    assert u.f("d") != u.f("a")


def test_fixture_path_prefix():
    assert lb.fixture_path("pcbench__4_digit_hex_display_4_digit_display") is not None
    assert lb.fixture_path("no_such_board") is None
