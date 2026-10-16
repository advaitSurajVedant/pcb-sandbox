"""pcb-nbpp: --grid-fine is a default-off switch of the grid fallback; gridroute accepts the extra argument."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.fr_keepout import fallback  # noqa: E402


def test_grid_fine_default_off():
    assert fallback.GRID_FINE is False
    assert "grid-fine" not in fallback.grid_extra_args()


def test_gridroute_knows_switch():
    src = Path("router/fr_keepout/gridroute.py").read_text()
    assert '"grid-fine" in sys.argv[10:]' in src
