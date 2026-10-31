import collections
import glob
import json

R = collections.Counter()
A = collections.Counter()
out = ["# E265 step 1 (informational)", "board | n_noP | A found/legal | B | C | D | E | rejects n/legal"]
tot = collections.Counter()
union = set()
for f in sorted(glob.glob("runs/builder/e265/*.json")):
    d = json.load(open(f))
    row = [d["board"][-28:], str(d["n_noP"])]
    for s in "ABCDE":
        fo = sum(x["found"] for x in d[s])
        lg = sum(bool(x.get("legal")) for x in d[s])
        row.append("%d/%d" % (fo, lg))
        tot[s + "f"] += fo
        tot[s + "l"] += lg
        for x in d[s]:
            if x.get("legal"):
                union.add((d["board"], x["net"], x["cls"]))
            elif x["found"]:
                for t, n in x["types"].items():
                    A[(s, t)] += n
    nl = sum(bool(x.get("legal")) for x in d["rej"])
    row.append("%d/%d" % (d["n_rej"], nl))
    tot["rej"] += d["n_rej"]
    tot["rejl"] += nl
    for x in d["rej"]:
        for t, n in x["types"].items():
            R[t] += n
        if not x["types"]:
            R["(none: shorts/count only)"] += 1
    out.append(" | ".join(row))
out.append("TOTAL " + json.dumps(dict(tot)) + " distinct legal opens over settings: %d" % len(union))
out.append("rejects by new DRC rule: " + json.dumps(dict(R)))
out.append("illegal found paths (setting:rule): " + json.dumps({"%s:%s" % k: v for k, v in A.items()}))
open("runs/builder/e265/s1.md", "w").write("\n".join(out) + "\n")
print("\n".join(out)[:2500])
