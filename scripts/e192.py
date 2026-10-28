"""E192 step 1 (informational): lift-and-relay on one saved v40 e14 run-1 board. usage: e192.py karabas|P8000|PSLab"""
import json, shutil, sys, time, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
RUN = ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2"
AUT = ROOT / "runs/autopsy/fr-keepout@v40-e14-c1/dev-v2-rs2"
B = {"karabas": "pcbench__karabas-nano_karabas-nano-revB", "P8000": "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator",
     "PSLab": "pcbench__kitspace_PSLab"}
OUT = ROOT / "runs/builder/e192"
LIM = float(os.environ.get("E192_S", "520"))


def main(short):
    from router.fr_keepout import ripup_pass
    s0 = RUN / B[short] / "s0"
    d = OUT / short
    d.mkdir(parents=True, exist_ok=True)
    for f in ("routed.kicad_pcb", "routed.kicad_pro", "input.kicad_pcb", "input.kicad_pro"):
        if (s0 / f).exists():
            shutil.copyfile(s0 / f, d / f)
    aut = json.loads((AUT / (B[short] + ".json")).read_text())
    opens = [o for o in aut["list"] if o.get("class") == "wires"]
    info = ripup_pass.ripup_pass(d / "routed.kicad_pcb", d / "input.kicad_pcb", opens, time.monotonic() + LIM,
                                 extra_args=["grid-rules", "grid-net-width", "grid-legal"])
    info["wires_opens"] = len(opens)
    (d / "result.json").write_text(json.dumps(info, indent=1, default=str))
    print(json.dumps({k: v for k, v in info.items() if k not in ("tries", "rejects")}, default=str))


if __name__ == "__main__":
    main(sys.argv[1])
