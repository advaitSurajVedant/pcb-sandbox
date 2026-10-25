import json
from pathlib import Path

D = Path("runs/builder/e089")
bs = ["bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"]
r = {b: json.load(open(D / (b + ".json"))) for b in bs}
for b in bs:
    r[b].pop("fanout_pads", None)
(D / "funnel.json").write_text(json.dumps(r, indent=1))
st = list(r[bs[0]]["nets_per_stage"])
print("stage".ljust(24), *[b[:8].rjust(9) for b in bs], "total")
for s in st:
    v = [r[b]["nets_per_stage"][s] for b in bs]
    print(s.ljust(24), *[str(x).rjust(9) for x in v], sum(v))
print("bus nets".ljust(24), *[str(r[b]["bus_nets"]).rjust(9) for b in bs], sum(r[b]["bus_nets"] for b in bs))
