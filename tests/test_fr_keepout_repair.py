import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.fr_keepout import repair  # noqa: E402


def test_default_off():
    assert repair.ENABLED is False


def test_no_time_leaves_board_untouched(tmp_path):
    out = tmp_path / "b.kicad_pcb"
    out.write_text("x")
    info = repair.repair(out, out, tmp_path, time.monotonic() + 1, score_fn=lambda _p: (0, 1, 0))
    assert info["skipped"] == "time" and info["before"] == (0, 1, 0)
    assert out.read_text() == "x"
