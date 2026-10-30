import json, subprocess
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[1]
for b in ["tiny-8088_Computer", "karabas-nano_karabas-nano-revB", "P8000_WDC_Emulator_P8000_WDC_Emulator"]:
    i = R / f"runs/structure-freeze/dev-v2-rs2/pcbench__{b}/input.kicad_pcb"
    o = R / f"runs/builder/e227/{b}/base_drc.json"
    subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(o), str(i)], capture_output=True)
    print(b, dict(Counter(v["type"] for v in json.load(open(o))["violations"])))
