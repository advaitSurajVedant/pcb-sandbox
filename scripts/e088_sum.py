import json

BOARDS = ["bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"]
LAID = {}
for b in BOARDS:
    try:
        LAID[b] = json.load(open(f"runs/builder/e088/{b}/arm3/info.json"))
    except OSError:
        LAID[b] = None
out = {}
for b in BOARDS:
    a = json.load(open(f"runs/builder/e087/{b}.json"))
    n = json.load(open(f"runs/builder/e088/replay/{b}.json"))
    out[b] = {"bus_nets": a["bus_nets"], "rejected_before": a["net_any"], "rejected_after": n["net_any"],
              "core_before": a["core"], "core_after": n["core"], "core_alone_laid": LAID[b]}
    print(b, a["net_any"], "->", n["net_any"], n["core"]["pitch"], LAID[b] and LAID[b]["core_bus_nets_laid"])
json.dump(out, open("runs/builder/e088/s1.json", "w"), indent=1)
