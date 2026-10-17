from router.fr_keepout import __main__ as m, staged

DSN = '''(pcb x
  (network
    (net A (pins U1-1 U2-1))
    (net B (pins U1-2 U2-2))
    (net "N(1)" (pins U1-3 U2-3))
    (class kicad_default A B "N(1)"
      (circuit (use_via V))
    )
  )
  (wiring
  )
)
'''
SES = '''(session s (routes (network_out
      (net A
        (wire
          (path Top 250
            0 0
            100 0
          )
        )
        (via "V" 100 0)
      )
)))'''


def test_off_by_default():
    assert m.STAGED is False


def test_only_nets_and_wiring():
    o = staged.only_nets(DSN, {"A", "N(1)"})
    assert "(net B" not in o and '(class kicad_default A "N(1)"' in o
    w = staged.fixed_wiring(SES)
    assert "(wire (path Top 250 0 0 100 0) (net A) (type fix))" in w and '(via "V" 100 0 (net A) (type fix))' in w
    assert w in staged.with_wiring(DSN, w)


def test_merge_ses():
    ses2 = "(session s (routes (network_out\n      (net B\n        (wire (path Top 250 1 1 2 2))\n      )\n)))"
    out = staged.merge_ses(ses2, SES)
    assert "(net A" in out and "(net B" in out
