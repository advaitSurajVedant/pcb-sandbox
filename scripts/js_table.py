"""Build runs/builder/joint-search-v1/table.tsv (informational) from the step-2 outputs. Prints the rows."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from eval import metrics  # noqa: E402

R = "runs/builder/joint-search-v1"
B = {"mearm": "pcbench__mearm-base-pcb_ServoPCB", "progcc": "pcbench__prog-cc-100mA_prog-cc-100mA",
     "flypi": "pcbench__kitspace_flypi", "thinker": "pcbench__ThinkerShield_ThinkerShield",
     "nunchuk": "pcbench__nunchuk_rf_hw_NunchukRF_V3", "wavegen": "pcbench__wavegen_waveform-generator",
     "nrc2016": "pcbench__NRC2016_usb_sio", "deskbot": "pcbench__deskbot_breakout",
     "crossmix": "pcbench__bypass_crossmix_bypass_crossmix"}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


cols = ("board role unc0 err0 unc_final err_final tried kept wall_s budget over T0 shorts t2_state0 t2_final "
        "final_is_state0 sha_equal_s0").split()
rows = ["\t".join(cols)]
for k, b in B.items():
    d = f"{R}/{k}"
    i = json.load(open(f"{d}/info.json"))
    inp = f"data/boards/{b}/input.kicad_pcb"
    t = metrics.tiers(inp, f"{d}/out.kicad_pcb")
    t0 = metrics.tiers(inp, f"{d}/js-work/s0/out.kicad_pcb")
    sv = i.get("state0_value")
    mv = i["moves"]
    kept = [m for m in mv if m["kept"]]
    fe = kept[-1]["after"][2] if kept else (sv["errors"] if sv else "na")
    r = [k, "control" if k in ("deskbot", "crossmix") else "target",
         sv["unconnected"] if sv else "na_no_time", sv["errors"] if sv else "na",
         i["final_unconnected"] if sv else "na", fe, len(mv), i["kept_moves"], i["wall_s"], i["budget_s"],
         "yes" if i["wall_s"] > i["budget_s"] else "no", t["T0_integrity_ok"], t["T1_shorts"],
         round(t0["T2_legal_completion"], 4), round(t["T2_legal_completion"], 4), i["final_is_state0"],
         sha(f"{d}/out.kicad_pcb") == sha(f"{d}/js-work/s0/out.kicad_pcb")]
    rows.append("\t".join(map(str, r)))
open(f"{R}/table.tsv", "w").write("\n".join(rows) + "\n")
print("\n".join(rows))
