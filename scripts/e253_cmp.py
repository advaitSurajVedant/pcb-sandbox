import json
from collections import Counter

a = json.load(open("runs/builder/e253/strip/autopsy.json"))
h = json.load(open("runs/lead/e253/h.json"))


def k(c):
    return (c["net"], tuple(c["a"]), tuple(c["b"]))


s = {k(c): c["class"] for c in a["list"]}
w = [c for c in h["list"] if c["class"] == "wires"]
res = [s.get(k(c), "joined") for c in w]
print(len(w), dict(Counter(res)))
