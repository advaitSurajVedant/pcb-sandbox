"""pcb-yf8 housekeeping: fill pcb-byh run card outcome, write pcb-yf8 run card."""
import json

p = "registry/runs/2026-10-09-builder-pcb-byh-01.json"
d = json.load(open(p))
d["used"] = {"wall_s": 1800, "gpu_h": 0}
d["outcome"] = ("placement-v3 registered (task closed). P0 35 of 35, pad 0; 12 boards routed with v19 (300 s, seed 0): "
                "sipm-comp and anima T2 1.0; motor .749->.826, 74Logic .922->.944; a123 .988, rgb-led .985, 1-Wire .9375 "
                "(deleted copper); 5 controls T2 1.0 and faster. Informational; no Referee number yet.")
d["informational_metrics"]["routed_12"] = "sipm-comp,anima T2 1.0; motor .826; 74Logic .944; 5 controls 1.0"
d["status"] = "done"
json.dump(d, open(p, "w"), indent=1)

c = {
    "run_id": "2026-10-10-builder-pcb-yf8-01", "role": "builder", "task": "pcb-yf8",
    "hypothesis": "placement@v3 (placer --channel 1) gives a legal (P0) placement on pool candidates outside place-v1, "
                  "where it was not developed",
    "commit": "HEAD c3a6ce2 plus scripts/pool_place_v3.py, pool_summary.py (no router/ change)",
    "config": {"command": "router.place.placer {input} {fixed} {output} --budget-s 300 --channel 1", "seed": 0,
               "cpus": "8-15,24-31", "jobs": 8, "hard_limit_s": 120},
    "dataset": "runs/builder/pl candidates not in place-v1 (104 boards; ref_p0 true 22)", "seeds": [0],
    "budget": {"wall_s": 600, "gpu_h": 0}, "used": {"wall_s": 60, "gpu_h": 0},
    "outputs": ["scripts/pool_place_v3.py", "scripts/pool_summary.py", "runs/builder/placement-v3-pool/boards.jsonl",
                "runs/builder/placement-v3-pool/rows.jsonl", "runs/builder/placement-v3-pool/summary.json"],
    "informational_metrics": {
        "ref_p0_true": "p0_ok 21 of 22 (22nd has 0 free parts; placer exits 'no free parts'), pad-clean 21 of 21 placed",
        "ref_p0_false": "p0_ok 58 of 82, placed 68, pad-clean 68 of 68; 9 'no board area', 14 placer no-room",
        "slowest_placer_s": 8.5},
    "outcome": "No P0 failure on a board whose reference passes; the only miss is raspberrypi-3-usb-hub_usb_hub "
               "(0 free parts, placer raises NoRoom instead of copying the input; trivially legal). "
               "All 68 placed boards pad-clean.",
    "status": "done"}
json.dump(c, open("registry/runs/2026-10-10-builder-pcb-yf8-01.json", "w"), indent=1)
