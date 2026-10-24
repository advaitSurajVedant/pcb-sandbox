"""Debug: raster vs scorer on one core-only board: area = outline vs bbox, per layer."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from shapely.geometry import box  # noqa: E402
from eval import structure  # noqa: E402

out = Path(sys.argv[1])
c, w = float(sys.argv[2]), float(sys.argv[3])
brd = structure.read_board(out)
ol = structure.outlines([out])[str(out)]
print("outline", ol["closed"], ol["area"].bounds, ol["area"].area)
print("outline", structure.open_spaces(ol["area"], brd["layers"], brd["wires"], brd["vias"], brd["pads"], c, w))
print("bbox", structure.open_spaces(box(*ol["area"].bounds), brd["layers"], brd["wires"], brd["vias"], brd["pads"], c, w))
