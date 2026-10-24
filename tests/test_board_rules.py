"""E082: the DSN sent to Freerouting carries legal via padstacks (an SES via then reads back legal)."""
import re

from router.fr_keepout import rules

DSN = '''(pcb x
  (structure
    (boundary
      (path pcb 0  0 0  10000 0  10000 -10000  0 -10000  0 0)
    )
    (via "Via[0-1]_600:304_um" "Via[0-1]_600:305_um")
    (rule
      (width 200)
      (clearance 200)
    )
  )
  (library
    (padstack "Via[0-1]_600:304_um"
      (shape (circle F.Cu 600))
      (shape (circle B.Cu 600))
      (attach off)
    )
    (padstack "Via[0-1]_600:305_um"
      (shape (circle F.Cu 600))
      (shape (circle B.Cu 600))
      (attach off)
    )
  )
)
'''
MINIMA = {"min_via_diameter": 0.6, "min_through_hole_diameter": 0.3048, "min_via_annular_width": 0.13,
          "min_copper_edge_clearance": 0.3}


def _names(t):
    return re.findall(r'\(padstack\s+"(Via[^"]*)"', t)


def test_via_padstack_is_legal_after_rounding():
    t, ch = rules.legal_via_padstacks(DSN, MINIMA)
    names = _names(t)
    assert len(names) == len(set(names))  # duplicates merged
    for n in names:
        dia, drill = map(float, re.search(r"_([\d.]+):([\d.]+)_um", n).groups())
        assert drill >= 304.8 and (dia - drill) / 2 >= 130 - 1e-6 and dia >= 600
    assert "Via[0-1]_600:304_um" not in t


def test_boundary_pulled_in_to_edge_clearance():
    t, inset = rules.inset_boundary(DSN, 0.3)
    assert abs(inset - 100) < 1e-6
    assert "100 -100  9900 -100  9900 -9900  100 -9900  100 -100" in t
