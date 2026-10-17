from pathlib import Path

from router.fr_keepout import bundles, fallback

ROOT = Path(__file__).resolve().parents[1]
DATA = {"conns": [{"id": "A#0", "net": "A", "a": [0, 0], "b": [10, 0]}, {"id": "B#0", "net": "B", "a": [0, 1], "b": [10, 1]},
                  {"id": "C#0", "net": "C", "a": [0, 2], "b": [10, 2]}, {"id": "D#0", "net": "D", "a": [50, 50], "b": [60, 50]}],
        "bundles": [{"conns": ["C#0", "B#0", "A#0"], "nets": ["A", "B", "C"]}]}
TODO = [("D", "u1", "u2", (50, 50), (60, 50)), ("A", "u3", "u4", (0, 0), (10, 0)), ("C", "u5", "u6", (10, 2), (0, 2)),
        ("B", "u7", "u8", (0, 1), (10, 1))]


def test_order_bundled_first_in_lane_order():
    out, n = bundles.order_open(TODO, DATA)
    assert n == 3
    assert [t[0] for t in out] == ["C", "B", "A", "D"]


def test_order_deterministic_and_off_when_no_bundles():
    assert bundles.order_open(TODO, DATA) == bundles.order_open(TODO, DATA)
    out, n = bundles.order_open(TODO, {"conns": [], "bundles": []})
    assert out == TODO and n == 0


def test_switch_defaults_off():
    assert fallback.BUNDLE_ORDER is False


def test_compute_sub_runs_on_input_board():
    b = ROOT / "runs/fixtures/4_digit_hex_display_4_digit_display/raw.kicad_pcb"
    if not b.exists():
        return
    d = bundles.compute_sub(b, 120)
    assert d and d["conns"] and "bundles" in d
