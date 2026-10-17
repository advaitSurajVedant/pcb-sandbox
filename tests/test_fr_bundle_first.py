from router.fr_keepout import __main__ as m, netorder

DSN = """(network
    (net A
      (pins R1-1 R2-1)
    )
    (net "Net-(X Y)"
      (pins R3-1 R4-1)
    )
    (net C
      (pins R5-1 R6-1)
    )
    (class kicad_default A "Net-(X Y)" C
      (circuit (use_via x))
    )
  )"""


def test_switch_off_by_default():
    assert m.BUNDLE_FIRST is False


def test_no_bundle_text_identical():
    assert netorder.reorder(DSN, []) == (DSN, 0)
    assert netorder.reorder(DSN, [{"conns": ["a", "b"], "nets": ["nothere"]}])[0] == DSN


def test_bundle_nets_first_widest_first():
    b = [{"conns": ["a", "b"], "nets": ["C"]}, {"conns": ["a", "b", "c"], "nets": ["Net-(X Y)"]}]
    t, n = netorder.reorder(DSN, b)
    assert n == 2
    assert t.index("Net-(X Y)") < t.index("(net C") < t.index("(net A")
    assert t.count("(net ") == 3
    assert t[t.index("(class"):] == DSN[DSN.index("(class"):]
