"""v9 reroute helpers (pcb-bcv): keepout box shrink and the skip-on-low-time path."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.fr_keepout import reroute  # noqa: E402


def test_shrink_keeps_centre():
    s = reroute._shrink({"layer": "F.Cu", "box": (0.0, 0.0, 4.0, 2.0)})
    k = reroute.KEEPOUT_SCALE
    cx, cy = 2.0, 1.0
    assert s["layer"] == "F.Cu"
    assert abs(s["box"][0] - (cx - 2.0 * k)) < 1e-9 and abs(s["box"][3] - (cy + 1.0 * k)) < 1e-9


def test_skips_when_time_short(tmp_path):
    info = reroute.reroute(tmp_path / "o.kicad_pcb", None, None, None, tmp_path, [], reroute.MIN_S - 1)
    assert info["skipped"] == "time"
