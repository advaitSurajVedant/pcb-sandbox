import sys, json, glob
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from router import e589_launch as L
from router.place import bigfirst_any as G, pcb_ops

V = L.V10
BS = ["FlashProgrammer_flash_programmer", "LiPoSensor_lipo_sensor", "kitspace_USB-C-Screen-Adapter-LDR6023SS",
      "LED_port-status_LED_port-status", "newer-motor-controllers_stm32f407riser", "TMC261-stepstick_TMC261-stepstick-v1.1"]
res = {}
for b in BS:
    S = V / b / "place"
    try:
        d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
        ch = G.chain(d)
        pl = L.poses((S / "placed.kicad_pcb").read_text()) if (S / "placed.kicad_pcb").is_file() else {}
        ours = {r: pl[r][:3] for r in ch["big"] if r in pl}
        cs = G.candidates_any(d, ours)
        res[b] = {"big": ch["big"], "n_cand": len(cs), "ids": sorted(cs) if isinstance(cs, dict) else list(range(len(cs)))}
    except Exception as e:
        res[b] = {"err": repr(e)[:200]}
    print(b[:30], {k: (v if k != "ids" else len(v)) for k, v in res[b].items()}, flush=True)
Path(ROOT / "runs/e597/tableB_counts.json").write_text(json.dumps(res, indent=1))
