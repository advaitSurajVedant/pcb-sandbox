import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval import sexpr  # noqa: E402
from router.fr_keepout import bundle_ripup, fallback  # noqa: E402

SRC = """(kicad_pcb (net 0 "") (net 1 "A") (net 2 "B") (net 3 "C")
  (footprint "F" (at 0 0)
    (pad "1" smd rect (at 0 0) (size 1 1) (layers "F.Cu") (net 1 "A") (uuid "pa"))
    (pad "2" smd rect (at 10 0) (size 1 1) (layers "F.Cu") (net 1 "A") (uuid "pb")))
  (segment (start 2 0) (end 8 0) (width 0.2) (layer "F.Cu") (net 2) (uuid "s1"))
  (segment (start 2 0.3) (end 8 0.3) (width 0.2) (layer "F.Cu") (net 3) (uuid "s2"))
  (segment (start 2 30) (end 8 30) (width 0.2) (layer "F.Cu") (net 3) (uuid "s3")))"""
BUNDLES = {"bundles": [{"conns": ["B#0", "C#0"], "nets": ["B", "C"]}]}


def _setup(tmp_path):
    out = tmp_path / "b.kicad_pcb"
    out.write_text(SRC)
    return out


def test_flag_off_by_default():
    assert bundle_ripup.ENABLED is False


def test_blockers_find_bundle_wires_in_corridor():
    tree = sexpr.parse(SRC)
    blk = bundle_ripup.blockers(tree, "A", (0, 0), (10, 0), {"B": 0, "C": 0}, 0.2, 0.15)
    assert blk == {0: ["s1", "s2"]}          # s3 is far away
    assert bundle_ripup.blockers(tree, "A", (0, 0), (10, 0), {}, 0.2, 0.15) == {}   # not in a bundle


def test_no_bundles_or_no_time_leaves_board_identical(tmp_path):
    out = _setup(tmp_path)
    assert bundle_ripup.bundle_ripup(out, out, tmp_path, time.monotonic() + 1000, None)["skipped"]
    info = bundle_ripup.bundle_ripup(out, out, tmp_path, time.monotonic() + 1, BUNDLES, score_fn=lambda p: (0, 1, 0),
                                     track_w=0.2, gap=0.15)
    assert out.read_text() == SRC and info["kept"] == 0


def _run(tmp_path, score_after):
    out = _setup(tmp_path)
    calls = []
    scores = iter([(0, 2, 0), score_after])
    opened = [("A", "pa", "pb", (0, 0), (10, 0))]

    def fb(cand, dl, order):
        calls.append(order)
        return {"added": 1}
    info = bundle_ripup.bundle_ripup(out, out, tmp_path, time.monotonic() + 1000, BUNDLES,
                                     open_fn=lambda p: opened if not calls else [], score_fn=lambda p: next(scores),
                                     fallback_fn=fb, track_w=0.2, gap=0.15)
    return out, info, calls


def test_restored_attempt_leaves_board_byte_equal(tmp_path):
    out, info, calls = _run(tmp_path, (0, 2, 0))       # opens do not fall
    assert out.read_text() == SRC and info["kept"] == 0 and calls == [["A", "B", "C"]]
    assert info["attempts"][0]["kept"] is False


def test_attempt_with_more_errors_is_restored(tmp_path):
    out, info, _ = _run(tmp_path, (0, 1, 5))           # opens fall, errors rise
    assert out.read_text() == SRC and info["kept"] == 0 and info["after"] == (0, 2, 0)


def test_kept_attempt_lowers_opens(tmp_path):
    out, info, _ = _run(tmp_path, (0, 1, 0))
    assert info["kept"] == 1 and info["after"] == (0, 1, 0)
    txt = out.read_text()
    assert '"s1"' not in txt and '"s2"' not in txt and '"s3"' not in txt   # the whole bundle's nets were ripped


def test_net_order_puts_target_then_bundle_first_and_default_is_unchanged():
    todo = [("X", "1", "2"), ("C", "3", "4"), ("A", "5", "6"), ("B", "7", "8")]
    assert fallback._by_order(todo, None) is todo
    assert [t[0] for t in fallback._by_order(todo, ["A", "B", "C"])] == ["A", "B", "C", "X"]
