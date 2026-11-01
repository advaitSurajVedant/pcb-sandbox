import json, sys
from pathlib import Path
sys.path.insert(0, "scripts"); sys.path.insert(0, ".")
import e308_table as T
D = Path("runs/builder/e299b/karabas").resolve()
r = T.row(D); r["missing_mm_e306"] = 389
Path("runs/builder/e308/baseline.json").write_text(json.dumps({"karabas_e299b": r}))
print(r["bundle"], r["clashes"], r["unconnected"]["05"])
