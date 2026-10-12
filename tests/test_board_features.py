"""board_features counts agree with tools/board_summary.py --json on 2 boards (pcb-vjg4)."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import board_features as bf  # noqa: E402

BOARDS = [ROOT / "data/boards/carte_test/input.kicad_pcb",
          ROOT / "data/boards/placement/1-Wire-Wing-pcb_1-Wire_Wing/input.kicad_pcb"]


def test_counts_match_board_summary():
    for p in BOARDS:
        f, _ = bf.features(p)
        s = json.loads(subprocess.run([sys.executable, str(ROOT / "tools/board_summary.py"), str(p), "--json"],
                                      capture_output=True, text=True, check=True).stdout)
        assert f["connections"] == s["connections_to_route"]
        assert f["nets"] == s["routable_nets"]
        assert f["copper_layers"] == len(s["copper_layers"])
        assert f["area_cm2"] == round(s["outline"]["w_mm"] * s["outline"]["h_mm"] / 100, 3)
        assert 0 < f["components"] <= s["footprints"]
        assert f["pads"] >= 2 * f["nets"]
