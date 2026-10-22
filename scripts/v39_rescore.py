"""pcb-axzf (informational): copy the suite's sidecar files beside each routed board, rescore, rewrite row.json."""
import json
import shutil
import sys

sys.path.insert(0, ".")
from pathlib import Path  # noqa: E402

from eval import metrics  # noqa: E402

root = Path("runs/builder/fr-keepout-v39")
for d in sorted(p for p in root.iterdir() if (p / "row.json").is_file()):
    src = Path("eval/suites/rs/dev-v2-rs2") / ("pcbench__" + d.name)
    for f in src.glob("input.*"):
        if f.suffix != ".kicad_pcb" and not (d / f.name).exists():
            shutil.copyfile(f, d / f.name)
    row = json.loads((d / "row.json").read_text())
    tt = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 600)
    row["clean"] = bool(tt.get("clean_pass"))
    row["flags"] = tt.get("flags")
    row["tiers"] = {k: v for k, v in tt.items() if k.startswith("T") and not isinstance(v, (dict, list))}
    row["added_zones"] = tt["detail"].get("added_zones")
    row["error"] = tt["detail"].get("error")
    (d / "row.json").write_text(json.dumps(row, indent=1))
    print(d.name[:30], row["clean"], row["runtime_s"], row["tiers"], row["added_zones"], row["error"])
