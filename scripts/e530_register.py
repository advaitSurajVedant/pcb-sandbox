import json, os, subprocess
T = os.environ.get("TMPDIR", "/tmp")
st = json.load(open(T + "/stages.json"))
for s in st:
    if s["id"] == "trunks":
        s["label"] = "Bus wires NOT laid (stored trunks off)"
        s["does"] = ("Skipped: PCB_E530_NOTRUNK=1 makes the stored bus plan lookup return nothing, so no trunk wire is laid before "
                     "Freerouting; every board runs as if it had no plan. Env differs from v69 only by this flag.")
        s["params"] = {"PCB_E530_NOTRUNK": "1", "PCB_E329": "1", "E329_PLAN_DIR": "data/trunks", "PCB_E190": "1",
                       "boards_that_lose_their_plan": "Aleste, P8000, karabas-nano, kitspace_Control_20Board, srambo_1, tiny-8088"}
json.dump(st, open(T + "/stages70.json", "w"))
S = ("v69 (v63 plus pad rings) with the stored bus trunks turned off by one flag (PCB_E530_NOTRUNK=1): no bus wire is laid "
     "before Freerouting on the 6 boards that have a plan. Nothing else differs from v69 (no necks, no E394).")
r = subprocess.run(["python3", "tools/lab.py", "version", "add", "fr-keepout-v70", "--parent", "fr-keepout-v69", "--exp", "E530",
                    "--summary", S, "--stages", T + "/stages70.json"], capture_output=True, text=True)
print(r.returncode, (r.stdout + r.stderr)[-400:])
