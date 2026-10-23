"""pcb-fvf0 (v45): --dangling-trim-overhang moves a dangling track's free end to its nearest interior contact."""
from eval import sexpr
from router.fr_keepout import __main__ as m
from router.fr_keepout import trim

BOARD = """(kicad_pcb (net 0 "") (net 1 "N") (net 2 "M")
 (segment (start 0 0) (end 10 0) (width 0.2) (layer "B.Cu") (net 1) (uuid "a"))
 (segment (start 8 0.03) (end 8 5) (width 0.2) (layer "B.Cu") (net 1) (uuid "b"))
 (segment (start 3 0.01) (end 3 5) (width 0.2) (layer "B.Cu") (net 2) (uuid "c"))
 (segment (start 5 0) (end 5 5) (width 0.2) (layer "F.Cu") (net 1) (uuid "d")))"""


def _seg(tree, u):
    return next(c for c in tree if sexpr.head(c) == "segment" and sexpr.find(c, "uuid")[1] == u)


def test_flag_off_by_default():
    assert m.DANGLING_TRIM is False


def test_free_end_moves_to_nearest_same_net_same_layer_contact():
    tree = sexpr.parse(BOARD)
    # net 2 end at x=3 and the F.Cu end at x=5 are ignored; the B.Cu net-1 end at x=8 is the contact
    assert trim.plan(tree, _seg(tree, "a"), (0.0, 0.0), pads=[]) == ("start", (8.0, 0.03))
    assert trim.plan(tree, _seg(tree, "a"), (10.0, 0.0), pads=[]) == ("end", (8.0, 0.03))


def test_no_interior_contact_means_no_trim():
    tree = sexpr.parse(BOARD)
    assert trim.plan(tree, _seg(tree, "b"), (8.0, 5.0), pads=[]) is None
