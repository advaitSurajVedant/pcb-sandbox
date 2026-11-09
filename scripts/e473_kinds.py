import json, collections
d = json.load(open("runs/builder/e473/rowb_euclid/dbg_clash.json"))
c = collections.Counter(); fa = collections.Counter()
for x in d:
    k = ("F" if x["qi"][1] else "L") + ("F" if x["qj"][1] else "L"); c[k] += 1
print(dict(c))
f = json.load(open("runs/builder/e473/rowb_euclid/fans.json"))
print("unchained n", len(f["unchained_pins"]))
