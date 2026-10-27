import json
p = "/tmp/claude-1000/s.json"
d = json.load(open(p))
st = d if isinstance(d, list) else d["stages"]
for s in st:
    if s["id"] == "import":
        s["does"] = ("Reads Freerouting's result back; a thin wire Freerouting made on purpose is widened only as far "
                     "as its gaps allow (widen_necked), not to full class width.")
        s.setdefault("params", {})["widen"] = "necked-gap-limited (v40: every wire to class width)"
json.dump(st, open(p, "w"))
