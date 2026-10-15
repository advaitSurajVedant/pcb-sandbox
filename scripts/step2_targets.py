"""pcb-0lqp step 2: per-board crossings (off vs w4+turn rule) for the 3 targets and 5 clean boards, from step2.json."""
import json
d = json.load(open("runs/builder/pcb-0lqp/step2.json"))["boards"]
T = ["bee-light-measurement-matrix_bee-light-measurement-matrix", "fan_controller_fan_controller",
     "Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M"]
C = ["NRC2016_z80", "wavegen_wavegen-alt", "bypass_crossmix_bypass_crossmix", "iCE40-IO_ICE40-IO_Rev_A",
     "filament_extruder_extruder"]
better = 0
out = {}
for kind, ids in (("target", T), ("clean", C)):
    for b in ids:
        k = next((x for x in d if x == b or x.endswith(b) or b in x), None)
        r = d.get(k, {})
        off, on = r.get("off", {}), r.get("w4", {})
        out[b] = {"kind": kind, "id": k, "off_cross": off.get("cross"), "on_cross": on.get("cross"),
                  "off_len": off.get("len_mm"), "on_len": on.get("len_mm"),
                  "off_outside": off.get("outside"), "on_outside": on.get("outside"), "turned_ok": on.get("ok")}
        if kind == "target" and on.get("cross") is not None and on["cross"] < off["cross"]:
            better += 1
        print(kind, b[:28], off.get("cross"), on.get("cross"), off.get("outside"), on.get("outside"))
rule_route = better >= 2
json.dump({"targets_better": better, "rule_says_route": rule_route, "boards": out},
          open("runs/builder/pcb-0lqp/step2_targets.json", "w"), indent=1)
print("targets_better", better, "route", rule_route)
