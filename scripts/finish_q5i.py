"""One-off: bump fr-keepout to v7, write the pcb-q5i run card, append the pending entry."""
import json

p = "router/candidates/fr-keepout.json"
d = json.load(open(p))
d["version"] = 7
d["note"] = ("v7 (pcb-q5i): post-import clear_starved pass: DRC starved_thermal pads (GND-zone thermal spokes cut by "
             "routed copper) get routed copper within 1.6/2.6/4.0 mm on the zone layer deleted, zones refilled, then "
             "a second legalize drops the dangling stubs; stops the evaluator stripping the whole zone fill "
             "(4 smoke boards T2 .70-.83 -> .90-.99). ") + d["note"]
json.dump(d, open(p, "w"))
c = {
    "run_id": "2026-10-08-builder-q5i-starved-01", "role": "builder", "task": "pcb-q5i",
    "hypothesis": "Freerouting copper cuts the thermal spokes of 1-5 GND pads per board; DRC starved_thermal makes "
                  "the evaluator strip the whole GND fill. Deleting routed copper near the starved pads and "
                  "refilling removes the error and keeps the fill.",
    "diagnosis": "starved pads (input has none): carte_test U2 pad60, U4 pad13 (B.Cu GND, 1 spoke of 2); interf_u "
                 "JP1 15, U2 10 (1 spoke), U3 1, U3 19, U9 C4 (spokes to isolated island); complex_hierarchy C203 "
                 "pad2 (1 spoke); mixer IC2 pad4 B.Cu (1 spoke). Cause: routed tracks/vias cross the pad "
                 "thermal-relief area on the zone layer; details runs/builder/starved_diag.json "
                 "(scripts/starved_diag.py).",
    "commit": "uncommitted (driver commits)",
    "config": {"router": "fr-keepout v7 (legalize.clear_starved + second legalize)",
               "evaluator": "HEAD eval, spec fr-keepout-wip, 4 boards, informational"},
    "dataset": "smoke-v1 carte_test, interf_u, complex_hierarchy, multichannel_mixer", "seeds": [0],
    "budget": {"wall_s": 300, "gpu_h": 0}, "used": {"wall_s": 400, "gpu_h": 0},
    "outputs": ["runs/eval/fr-keepout-wip/smoke", "router/fr_keepout/legalize.py", "tests/test_starved.py"],
    "informational_metrics": {
        "T2 v6 referee -> v7 wip": {"carte_test": [0.706, 0.904], "interf_u": [0.790, 0.91],
                                    "complex_hierarchy": [0.777, 0.991], "multichannel_mixer": [0.830, 0.93]},
        "stripped_zone_fills": 0, "starved_thermal": 0, "T1": 0, "T0_failures": 0, "mean_T2_4boards": 0.934},
}
json.dump(c, open("registry/runs/2026-10-08-builder-q5i-starved-01.json", "w"), indent=1)
open("registry/pending.txt", "a").write("fr-keepout@v7\n")
