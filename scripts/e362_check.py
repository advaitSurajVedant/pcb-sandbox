import glob, json, os, re, sys
sys.path.insert(0, ".")
from router.fr_keepout import e142_layers as L

rows = ["E362 dsn check: per board, held nets (plan) with a valid use_layer after writer, board.dsn(pass1 saved) / p2-*.dsn (writer applied)"]
for short in sorted(os.listdir("router/e358")):
    pf = f"router/e358/{short}/plan.json"
    if not os.path.exists(pf):
        continue
    plan = json.load(open(pf))
    for d in sorted(glob.glob(f"runs/builder/e358/{short.split('_')[0]}*/r1/fr-work")):
        for f in sorted(glob.glob(d + "/p2-?.dsn"))[:1] + [d + "/board.dsn"]:
            t = open(f, errors="ignore").read()
            t2, st = L.apply(t, plan) if "_e142_" not in t else (t, {"nets": -1})
            names = L.layer_names(t2)
            valid = set(re.findall(r"\(layer\s+(\"[^\"]*\"|[^\s()\"]+)", t2[t2.find("(structure"):]))
            uls = re.findall(r"\(use_layer\s+(\"[^\"]*\"|[^\s()\"]+)\)", t2)
            ok = all(u in valid for u in uls)
            rows.append("%s %s plan=%d nets_enforced=%d use_layer_lines=%d all_names_valid=%s %s" % (
                short[:14], os.path.basename(f), len(plan), st["nets"], len(uls), ok, names))
open("runs/builder/e362/dsn_check.txt", "w").write("\n".join(rows[:20]) + "\n")
print("\n".join(rows[:20]))
