import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pcbnew  # noqa: E402

from router.place import pin_rows as pr  # noqa: E402

d = Path("data/boards/placement") / sys.argv[1]
b = pcbnew.LoadBoard(str(d / "input.kicad_pcb"))
e = b.GetBoardEdgesBoundingBox()
print("outline", e.GetX() / 1e6, e.GetY() / 1e6, (e.GetX() + e.GetWidth()) / 1e6, (e.GetY() + e.GetHeight()) / 1e6)
fps = {f.GetReference(): f for f in b.GetFootprints()}
for r in sys.argv[2:]:
    print(r, [round(v, 1) for v in pr._bb(fps[r])], fps[r].GetOrientationDegrees())
