import json, re, os, sys, importlib.util
R = "runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/"
src = open("scripts/e457_stages.py").read().split("out = {}")[0]
src = src.replace('W = "runs/builder/e453/c1/work/plain-karabas-nano_karabas-nano-revB"', 'W = "%s"' % R[:-1])
src = src.replace("runs/builder/e457", "runs/builder/e463")
exec(src)
SETS = [("J5", "RN5"), ("J6", "U2"), ("RN5", "U6"), ("J5", "U6"), ("U1", "U2")]
pts = {}
for name, fn, arg in (("1_cache", from_cache, None), ("2_pass1_in", from_dsn, F + "board.dsn"), ("3_pass1_out", from_ses, F + "board.ses")):
    ws, nv = fn(arg) if arg else fn()
    score(name, ws)
    pts[name] = ("runs/builder/e463/%s.kicad_pcb" % name, len(ws), nv)
pts["4_final"] = (R + "routed.kicad_pcb", 0, 0)
res = {}
for k, (p, nw, nv) in pts.items():
    r = A.bundles_only(W + "/input.kicad_pcb", p, D)
    seen = {}
    for b in r["list"]:
        key = (b["a"], b["b"])
        if key in SETS and key not in seen:
            seen[key] = (b["ours_mm"], b["designer_mm"], len(b["nets"]))
    res[k] = dict(wires=nw, vias=nv, sets={"%s-%s" % s: seen.get(s) for s in SETS})
json.dump(res, open("runs/builder/e463/table.json", "w"), indent=1)
for k, v in res.items():
    print(k, v["wires"], v["vias"], {a: (c[0] if c else None) for a, c in v["sets"].items()}, "sum", round(sum(c[0] for c in v["sets"].values() if c), 1))
print("des", {a: (c[1], c[2]) for a, c in res["4_final"]["sets"].items()})
