"""pcb-qehh (v39): opt-in widest-nets-first DSN order (--widest-first)."""
from router.fr_keepout import widthfirst

DSN = """(pcb x
  (resolution um 10)
  (network
    (net "A" (pins U1-1 U2-1))
    (net "B" (pins U1-2 U2-2))
    (net "C" (pins U1-3 U2-3))
    (class kicad_default "A" (circuit (use_via V)) (rule\n (width 200)\n (clearance 200)\n ))
    (class W4 "B" (circuit (use_via V)) (rule
 (width 400)
 (clearance 200)
 ))
    (class W8 "C" (circuit (use_via V)) (rule
 (width 800)
 (clearance 200)
 ))
  )
)"""


def _order(text):
    return [text.index('(net "%s"' % n) for n in "ABC"]


def test_off_by_default():
    assert widthfirst.ENABLED is False


def test_widest_first_stable():
    out, n = widthfirst.reorder(DSN)
    assert n == 2
    a, b, c = _order(out)
    assert c < b < a
    assert out.count("(net ") == DSN.count("(net ")


def test_single_width_unchanged():
    one = DSN.replace("(width 400)", "(width 200)").replace("(width 800)", "(width 200)")
    assert widthfirst.reorder(one) == (one, 0)
