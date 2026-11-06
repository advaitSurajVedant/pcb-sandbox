from router.fr_keepout.snap_ends import snap_dsn

DSN = """(pcb x
  (structure
    (rule
      (clearance 200)
    )
  )
  (placement
    (component R
      (place R1 1000.000000 -1000.000000 front 0.000000)
      (place R2 5000.000000 -1000.000000 front 0.000000)
    )
  )
  (library
    (image R
      (pin Rect[T]Pad_1_um 1 0 0)
    )
    (padstack Rect[T]Pad_1_um
      (shape (rect F.Cu -500 -300 500 300))
      (attach off)
    )
    (padstack "Via[0-1]_800:400_um"
      (shape (circle F.Cu 800))
      (shape (circle B.Cu 800))
      (attach off)
    )
  )
  (network
    (net N
      (pins R1-1 R2-1)
    )
    (via "Via[0-1]_800:400_um")
  )
  (wiring
%s
  )
)
"""


def run(w):
    return snap_dsn(DSN % w)


def test_end_snaps_to_pad_centre():
    out, st = run("    (wire (path F.Cu 250  1000.004 -1000.003  5000.0 -1000.0)(net N))")
    assert "1000.0 -1000.0 5000.0 -1000.0" in out and st["moved"] == 1


def test_far_end_stays():
    out, st = run("    (wire (path F.Cu 250  1100.0 -1000.0  5000.0 -1000.0)(net N))")
    assert "1100.0 -1000.0" in out and st["moved"] == 0


def test_wrong_layer_end_is_dropped():
    out, st = run("    (wire (path B.Cu 250  1000.0 -1000.0  3000.0 -1000.0)(net N))")
    assert st["vias_added"] == 1 and "(via \"Via" in out.split("(wiring")[1]


def test_tjunction_end_joins_wire_body():
    out, st = run("    (wire (path F.Cu 250  2000.0 -1000.0  4000.0 -1000.0)(net N))\n"
                  "    (wire (path F.Cu 250  3000.0 -1010.0  3000.0 -3000.0)(net N))")
    assert st["tjunctions"] == 1 and "2000.0 -1000.0 3000.0 -1000.0 4000.0 -1000.0" in out
