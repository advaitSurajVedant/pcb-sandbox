"""eval.sexpr: parse/dump round trip, quoting, malformed input."""
from __future__ import annotations

import pytest

from eval import sexpr
from eval.sexpr import Q

from .conftest import BOARD


def test_round_trip_fixture():
    t = sexpr.parse_file(BOARD)
    assert sexpr.head(t) == "kicad_pcb"
    assert sexpr.parse(sexpr.dump(t)) == t


def test_quoted_vs_bare_atoms():
    t = sexpr.parse('(net 3 "GND") ')
    assert t == ["net", "3", "GND"] and isinstance(t[2], Q) and not isinstance(t[1], Q)


def test_escapes_round_trip():
    t = ["p", Q('a "q" \\ b\nc')]
    assert sexpr.parse(sexpr.dump(t)) == t and isinstance(sexpr.parse(sexpr.dump(t))[1], Q)


@pytest.mark.parametrize("bad", ["(a (b)", "(a))", "", "x (a)", "(a) (b)"])
def test_malformed_rejected(bad):
    with pytest.raises(ValueError):
        sexpr.parse(bad)
