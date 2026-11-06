import json, collections
d = json.load(open("runs/builder/e400/layers.json"))
c = collections.Counter((x["win"], x["cls"], tuple(x["pad_layers"]), tuple(x["wire_layers"])) for x in d if x["cls"] == "edge_pin")
for k, v in sorted(c.items()):
    print(v, k)
