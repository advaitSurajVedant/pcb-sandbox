"""pcb-rrra: free-space regions. Two parallel wires, edge-to-edge gap g. Each is grown by c, so the strip between
them is g - 2c wide: gap 2c leaves no region; gap 2c + w/2 leaves a strip narrower than w (a sliver: one more
region, not usable)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from eval import sexpr  # noqa: E402
import free_space_regions as f  # noqa: E402

C = W = 0.2


def numbers(gap):
    d = W + gap
    edge = "".join(f'(gr_line (start {a} {b}) (end {x} {y}) (layer "Edge.Cuts") (width 0.1))'
                   for a, b, x, y in [(0, 0, 10, 0), (10, 0, 10, 10), (10, 10, 0, 10), (0, 10, 0, 0)])
    segs = "".join(f'(segment (start 0 {y}) (end 10 {y}) (width {W}) (layer "F.Cu") (net {n}))'
                   for y, n in ((5 - d / 2, 1), (5 + d / 2, 2)))
    t = sexpr.parse(f'(kicad_pcb (version 20240108) (layers (0 "F.Cu" signal) (2 "B.Cu" signal)) (net 0 "") (net 1 "A") (net 2 "B") {edge} {segs})')
    return f.board_numbers(t, C, W, {"F.Cu"})


def test_gap_two_c_no_sliver():
    n = numbers(2 * C)
    assert n["regions"] == 2 and n["usable_regions"] == 2


def test_gap_wider_leaves_sliver():
    n0, n1 = numbers(2 * C), numbers(2 * C + W / 2)
    assert n1["regions"] == n0["regions"] + 1
    assert n1["usable_regions"] == n0["usable_regions"]
    assert n1["sliver_share"] > n0["sliver_share"]
