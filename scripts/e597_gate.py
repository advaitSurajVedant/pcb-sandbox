import sys, json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from router import e589_launch as L
from router.place import bigfirst_any as G, pcb_ops
sys.argv = ["x", "none"]
import e594_preroute as P
L.OUT = ROOT / "runs/e597"
BS = ["FlashProgrammer_flash_programmer", "kitspace_USB-C-Screen-Adapter-LDR6023SS",
      "newer-motor-controllers_stm32f407riser", "TMC261-stepstick_TMC261-stepstick-v1.1"]
res = {}
for b in BS:
    S = L.V10 / b / "place"
    d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
    ch = G.chain(d)
    pl = L.poses((S / "placed.kicad_pcb").read_text())
    cs = G.candidates_any(d, {r: pl[r][:3] for r in ch["big"] if r in pl})

    def one(i):
        x = L.build_layout(b, "C%03d" % i, "state0", {r: tuple(v) for r, v in cs[i]["poses"].items()})
        ok = bool(x.get("p0"))
        if ok:
            dd = ROOT / x["dir"]
            c = P.count(P.drc(dd / "placed.kicad_pcb", dd))
            ok = c["shorts"] == 0 and c["clearance"] == 0 and c["zero_gap"] == 0 and x.get("pin_exact", True)
        return ok
    with ThreadPoolExecutor(3) as ex:
        oks = list(ex.map(one, range(len(cs))))
    res[b] = {"cands": len(cs), "gated": sum(oks), "ok_ids": [i for i, o in enumerate(oks) if o]}
    print(b[:30], res[b]["cands"], res[b]["gated"], flush=True)
    Path(ROOT / "runs/e597/tableB_gate.json").write_text(json.dumps(res, indent=1))
