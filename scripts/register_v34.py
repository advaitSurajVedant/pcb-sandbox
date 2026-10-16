import json

p = "router/candidates/fr-keepout.json"
d = json.load(open(p))
d["command"] = d["command"] + ["--fr-ripup", "--grid-legal"]
d["version"] = 34
d["note"] = ("v34 (pcb-2gkm): v31's command plus v30's switches --fr-ripup --grid-legal (the merge). Informational, "
             "fast loop 2 routes of 300 s: 4_digit, NRC2016, mearm-base, srambo_1 clean 2/2, hm-mod-rpi-rtc 1/2; "
             "ThinkerShield, kitspace_RPi_shield, kitspace_flypi, wavegen, bypass_crossmix, prog-cc-100mA clean 2/2. "
             "runs/builder/fr-keepout-v34/table.json. Earlier: " + d["note"])
json.dump(d, open(p, "w"), indent=1)
open("registry/pending.txt", "a").write("fr-keepout@v34\n")
json.dump({
    "run_id": "2026-10-16-builder-v34", "role": "builder", "task": "pcb-2gkm",
    "hypothesis": "v30's --fr-ripup --grid-legal and v31's --mask-clearance --grid-rules fix different boards; together they keep the union",
    "commit": "HEAD", "config": {"candidate": "fr-keepout@v34", "command": p,
                                  "switches": ["--grid-net-width", "--reroute-net-width", "--mask-clearance",
                                               "--grid-rules", "--fr-ripup", "--grid-legal"]},
    "dataset": "runs/builder/pcb-ykr5/step1/cases (11 boards)", "seeds": [0],
    "budget": {"wall_s": 300, "gpu_h": 0}, "used": {"wall_s": 1700, "gpu_h": 0},
    "outputs": ["runs/builder/fr-keepout-v34/table.json"],
    "informational_metrics": {"clean_routes": "21 of 22", "only_unclean": "hm-mod-rpi-rtc route 1, 1 open"},
    "status": "done"}, open("registry/runs/2026-10-16-builder-v34.json", "w"), indent=1)
