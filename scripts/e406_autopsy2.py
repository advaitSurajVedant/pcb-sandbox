"""E406 s2: autopsy causes for arms B and C. Writes runs/builder/e406/causes2.json."""
import importlib.util, json
from pathlib import Path

R = Path("/home/advait/pcb-sandbox")
spec = importlib.util.spec_from_file_location("autopsy", R / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
inp = R / "runs/eval/fr-keepout@v63-e14-c1/dev-v2-rs2/pcbench__nunchuk_rf_hw_NunchukRF_V3/s0/input.kicad_pcb"
res = {}
for wi in range(3):
    for arm in "BC":
        r = A.autopsy(str(R / f"runs/builder/e406/Nunchuk/w{wi}_t300/out{arm}.kicad_pcb"), str(inp))
        rows = [{"net": c["net"], "class": c["class"], "mm": c["length"]} for c in r["list"]]
        res[f"w{wi}_{arm}"] = rows
        cnt = {}
        for c in rows:
            cnt[c["class"]] = cnt.get(c["class"], 0) + 1
        print(f"w{wi} {arm}: {len(rows)} open {cnt}")
json.dump(res, open(R / "runs/builder/e406/causes2.json", "w"), indent=1)
