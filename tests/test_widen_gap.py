"""E169: widen_ses_to_class widens a necked wire only as far as the gaps allow."""
import re
from router.fr_keepout import keepout

DSN = """(pcb x
  (resolution um 10)
  (structure
    (rule
      (width 254)
      (clearance 200)
    )
  )
  (network
    (net A (pins))
    (net B (pins))
    (class c A B (circuit (use_via V)) (rule (width 500) (clearance 200)))
  )
)"""


def ses(wa, yb=0):
    return f"""(session x
  (routes
    (resolution um 10)
    (network_out
      (net A (wire (path F.Cu {wa} 0 0 100000 0)))
      (net B (wire (path F.Cu 5000 0 {yb} 100000 {yb})))
    )
  )
)"""


def widths(t):
    return [float(m) for m in re.findall(r"\(path F\.Cu ([\d.]+)", t)]


def test_far_neighbour_goes_full():
    t, n = keepout.widen_ses_to_class(ses(2488, 20000), DSN, legacy=False)
    assert widths(t)[0] == 5000 and n == 1


def test_tight_neighbour_limited_by_gap():
    # centre distance 4000 (0.4 mm); B half width 0.25; clearance 0.2 -> A half width <= 0 -> stays at 2488
    t, n = keepout.widen_ses_to_class(ses(2488, 8000), DSN, legacy=False)
    # B half 2500, clearance 2000: A half <= 8000-2500-2000 = 3500 -> width 7000 > class 5000? limited by class
    assert widths(t)[0] == 5000
    t, n = keepout.widen_ses_to_class(ses(2488, 6500), DSN, legacy=False)
    # A half <= 6500-2500-2000 = 2000 -> width 4000 (partial)
    assert widths(t)[0] == 4000


def test_no_room_keeps_width():
    t, n = keepout.widen_ses_to_class(ses(2488, 5500), DSN, legacy=False)
    assert widths(t)[0] == 2488 and n == 0


def test_near_class_width_goes_full_regardless():
    t, n = keepout.widen_ses_to_class(ses(4990, 6000), DSN, legacy=False)
    assert widths(t)[0] == 5000


def test_legacy_always_full():
    t, n = keepout.widen_ses_to_class(ses(2488, 6000), DSN, legacy=True)
    assert widths(t)[0] == 5000 and n == 1
