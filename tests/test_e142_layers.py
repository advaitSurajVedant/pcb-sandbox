from router.fr_keepout import e142_layers as L

DSN = '''(pcb x
  (network
    (net A (pins U1-1 U2-1))
    (class kicad_default A "N 2" C
      (circuit
        (use_via V)
      )
      (rule
        (width 254)
        (clearance 200)
      )
    )
    (class Power GND
      (circuit (use_via V))
      (rule (width 400))
    )
  )
)'''


def test_split():
    out, st = L.apply(DSN, {"A": "F.Cu", "N 2": "B.Cu"})
    assert st == {"classes_split": 1, "nets": 2}
    assert "(class kicad_default C" in out
    assert "(class kicad_default_e142_F A" in out and "(use_layer F.Cu)" in out
    assert '(class kicad_default_e142_B "N 2"' in out and "(use_layer B.Cu)" in out
    assert out.count("(use_via V)") == 4 and "(class Power GND" in out
    assert out.count("(") == out.count(")")


def test_paren_names():
    d = DSN.replace('"N 2"', '"Net-(C1-Pad1)"')
    out, st = L.apply(d, {"Net-(C1-Pad1)": "B.Cu"})
    assert '(class kicad_default_e142_B "Net-(C1-Pad1)"' in out and "(use_layer B.Cu)" in out
    assert "(class kicad_default A C" in out


def test_none():
    assert L.apply(DSN, {})[0] == DSN


def test_empty_plan_unchanged():
    out, st = L.apply(DSN, {})
    assert out == DSN and st["nets"] == 0
