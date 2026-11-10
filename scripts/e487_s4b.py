import json, collections, subprocess
from pathlib import Path
R = Path("/home/advait/pcb-sandbox"); E = R/"runs/builder/e487"
s = json.load(open(E/"s4_rows.json"))["summary"]["item5"]
ex = [x for x in s if x["in_A_via_opens"] == 0]
cr = [x for x in ex if x["our_bus_crossings"]]
print("B via opens", len(s), "not in A via", len(ex), "crossing our bus", len(cr),
      dict(collections.Counter(x["designer_layer"] for x in cr)),
      "min designer dist", min(x["designer_dist"] for x in cr), "designer via<=5mm", sum(1 for x in cr if x["designer_via_within_5mm"]))
out = {}
for a in ("A", "A2", "C"):
    f = E/a/("drc_%s.json" % a)
    p = subprocess.run([str(R/"tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all", "-o", str(f), str(E/a/"routed.kicad_pcb")], capture_output=True, text=True, timeout=280)
    try:
        d = json.load(open(f))
        out[a] = dict(viol=dict(collections.Counter(v["type"] for v in d.get("violations", []))),
                      unconnected=len(d.get("unconnected_items", [])))
    except Exception as e:
        out[a] = "err %s %s" % (e, p.stderr[-150:])
print(json.dumps(out))
(E/"s4_drc.json").write_text(json.dumps(out, indent=1))
