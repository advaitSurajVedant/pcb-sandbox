import json, glob, collections, sys
d = sys.argv[1] if len(sys.argv) > 1 else "base"
rej = []; allr = collections.Counter(); rule = collections.Counter(); unc = collections.Counter()
for f in sorted(glob.glob("runs/builder/e101/%s/*.events.json" % d)):
    b = f.split("/")[-1].split(".")[0]
    for e in json.load(open(f)):
        if e.get("reach") == "free" and "kept" in e:
            if e["kept"]: allr["kept"] += 1; continue
            e["board"] = b; rej.append(e)
            nd = e.get("new_by_obj") or {}
            if not nd: unc["no_new_viol_but_opens_not_down(%s)" % ("%d->%d" % tuple(e["unconn"]))[:0]] += 1
            for k, v in nd.items(): rule[k] += v
            if e["unconn"][1] >= e["unconn"][0]: unc["opens_not_down"] += 1
json.dump(rej, open("runs/builder/e101/rejects.json", "w"), indent=0)
print(len(rej), "rejected;", dict(allr)); print("opens_not_down:", unc["opens_not_down"])
for k, v in rule.most_common(12): print(v, k)
print("rejects with no new-by-object viol:", sum(1 for e in rej if not e.get("new_by_obj")))
