"""E520: E516/E519 checker on the 4 E520 bundles' designer copper (the copper seeded into designer-fixed)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e519_check as C
C.L.BLOCKING = [17, 0, 7, 18]
C.OUT = C.L.ROOT / "runs/builder/e520"
C.main()
