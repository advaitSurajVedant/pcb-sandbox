import json, glob, importlib.util
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); spec.loader.exec_module(ap)
f = "runs/autopsy/bundle-core@v1-e11-r1/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json"
d = json.load(open(f))
b = ap.parse_board(d["input"])
names = {p[7] for p in b["pads"] if p[7]}
bl = {n for o in d["list"] for n in o.get("blockers", [])}
print(len(names), len(bl), len(bl & names), list(names)[:4], list(bl)[:4])
print(type(b["pads"][0]), b["pads"][0])
