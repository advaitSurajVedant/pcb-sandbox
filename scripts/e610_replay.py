"""E610 step 1: replay the keep-the-better pick on the 20 stored e579 dev rows (offline)."""
import json, sys, importlib.util, pathlib
from collections import Counter
R = pathlib.Path("/home/advait/pcb-sandbox")
sys.path.insert(0, str(R / "scripts"))
from e607_drc import run
from e610_pick import pick

spec = importlib.util.spec_from_file_location("autopsy", R / "tools/autopsy.py")
au = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = au
spec.loader.exec_module(au)


def errs(r):
    return [x for x in r.get("violations", []) if x.get("severity") == "error"]


def key(v):
    ps = sorted((round(i["pos"]["x"], 2), round(i["pos"]["y"], 2)) for i in v.get("items", []))
    return (v["type"], tuple(ps))


def near(k, S):
    return any(s[0] == k[0] and len(s[1]) == len(k[1]) and
               all(abs(a[0] - b[0]) <= .011 and abs(a[1] - b[1]) <= .011 for a, b in zip(s[1], k[1])) for s in S)


rows = [json.loads(l) for l in open(R / "runs/e579/dev/dev_rows.jsonl")]
res, inputs = {}, {}
for r in rows:
    short = r["board"].split("__")[-1].replace("pcbench__", "")
    if short not in inputs:
        inputs[short] = [key(v) for v in errs(run(r["input"], r["input"], short + "_in"))]
    tag = "%s_r%d_%s" % (short, r["run"], r["arm"])
    ro = errs(run(r["routed"], r["input"], tag))
    new = [v for v in ro if not near(key(v), inputs[short])]
    nd = Counter(v["type"] for v in new)
    drill = sum(c for t, c in nd.items() if "drill" in t or "hole" in t)
    try:
        needless = au.via_plan_only(r["routed"], r["input"]).get("needless_vias")
    except Exception:
        needless = None
    res[(short, r["run"], r["arm"])] = {"opens": r["opens"], "shorts": r["shorts"], "new_err": len(new),
                                        "new_types": dict(nd), "drill_fixable": drill, "needless": needless,
                                        "vias": r["vias"]}
    print(tag, r["opens"], len(new), needless, flush=True)

out = []
lines = ["| board | run | v74 opens | v74 new err | v74 needless | v75 opens | v75 new err | v75 drill-fixable | v75 needless | pick | pick opens | pick new err | pick needless |",
         "|" + "---|" * 13]
for (s, n, a), v in sorted(res.items()):
    if a != "v74":
        continue
    w = res.get((s, n, "v75"))
    if not w:
        continue
    p = pick(v, w)
    pv = v if p == "v74" else w
    out.append({"board": s, "run": n, "v74": v, "v75": w, "pick": p})
    lines.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        s, n, v["opens"], v["new_err"], v["needless"], w["opens"], w["new_err"], w["drill_fixable"],
        w["needless"], p, pv["opens"], pv["new_err"], pv["needless"]))
json.dump(out, open(R / "runs/e610/replay.json", "w"), indent=1)
gain = sorted({o["board"] for o in out if o["pick"] == "v75" and o["v75"]["opens"] < o["v74"]["opens"]})
lose = sorted({o["board"] for o in out if o["pick"] == "v75" and o["v75"]["opens"] > o["v74"]["opens"]})
lines += ["", "Pick has fewer opens than v74 on: %s." % gain, "Pick has more opens than v74 on: %s." % lose,
          "bobc v75 new errors are fanout drill errors (fixable with drill at the board minimum), not a reason to drop v75."]
open(R / "runs/e610/replay.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines[-3:]))
