import sys, json
from pathlib import Path
sys.path.insert(0, ".")
from eval import drc
out = {}
for a in "APS":
    for s in range(3):
        d = Path("runs/builder/e511/%s%d" % (a, s))
        r = json.load(open(d / "rows.json"))
        try:
            x = drc.run(d / "routed.kicad_pcb", keep_json=d / "drc.json")
            sh, er = x["shorts"], x["errors"]
        except Exception as e:
            sh = er = "ERR " + str(e)[:60]
        out["%s%d" % (a, s)] = dict(opens=r["opens"], via=r["classes"]["via"], shorts=sh, drc_err=er,
                                    kk=[r["final"]["wire_mm"].get(k) for k in ("KK0", "KK1", "KK2")],
                                    vias=r["final"]["vias"], route_s=r["route_s"], budget=r["budget_s"])
        print(a, s, json.dumps(out["%s%d" % (a, s)]), flush=True)
json.dump(out, open("runs/builder/e511/table.json", "w"), indent=1)
