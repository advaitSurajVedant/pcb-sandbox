"""pcb-8ynd: --grid-legal is a default-off extra argument of the grid fallback."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.fr_keepout import fallback  # noqa: E402


def test_grid_legal_default_off_and_passed():
    assert "grid-legal" not in fallback.grid_extra_args()
    fallback.GRID_LEGAL = True
    try:
        assert "grid-legal" in fallback.grid_extra_args()
    finally:
        fallback.GRID_LEGAL = False


def test_candidate_command_has_switch():
    import json
    d = json.load(open("router/candidates/fr-keepout.json"))
    assert d["command"][-1] == "--grid-legal" and d["version"] == 30
