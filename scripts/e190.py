"""E190 step 1 (informational): last_pass alone on the saved v40 e14 run-1 final boards."""
import json, shutil, sys, time, os
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RUN = ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2"
B = {"Aleste": "pcbench__Aleste-520EX_aleste", "ExG": "pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield",
     "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"}
OUT = ROOT / "runs/e190"
LIM = float(os.environ.get("E190_S", "500"))


def go(short):
    from router.fr_keepout import last_pass
    s0 = RUN / B[short] / "s0"
    d = OUT / short
    d.mkdir(parents=True, exist_ok=True)
    for src, dn in (("routed.kicad_pcb", "routed.kicad_pcb"), ("routed.kicad_pro", "routed.kicad_pro"),
                    ("input.kicad_pcb", "input.kicad_pcb"), ("input.kicad_pro", "input.kicad_pro")):
        if (s0 / src).exists():
            shutil.copyfile(s0 / src, d / dn)
    summ = json.loads((s0 / "summary.json").read_text()) if (s0 / "summary.json").exists() else {}
    info = last_pass.last_pass(d / "routed.kicad_pcb", d / "input.kicad_pcb", time.monotonic() + LIM,
                              extra_args=["grid-rules", "grid-net-width", "grid-legal"])
    info["unused_e14_s"] = round(summ.get("budget_s", 0) - summ.get("runtime_s", 0), 1) if summ else None
    return short, info


if __name__ == "__main__":
    shorts = sys.argv[1:] or list(B)
    with Pool(len(shorts)) as p:
        res = dict(p.map(go, shorts))
    (OUT / ("strict_rows_" + "_".join(shorts) + ".json")).write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, default=str))
