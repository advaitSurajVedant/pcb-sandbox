import importlib.util, json
s = importlib.util.spec_from_file_location("ap", "tools/autopsy.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
cases = json.load(open("runs/builder/e155/cases.json"))
out = {}
for c in cases:
    b = m.parse_board(c["input"])
    nets = {}
    for p in b["pads"]:
        if p[7]:
            nets.setdefault(p[7], set()).add((p[0], p[1]))
    conn = sum(len(v) - 1 for v in nets.values() if len(v) > 1)
    x0, y0, x1, y1 = b["bbox"]
    area = (x1 - x0) * (y1 - y0)
    zin = sum(1 for z in b["zones"] if 0 < z[0] < len(b["layers"]) - 1)
    out[c["id"].replace("pcbench__", "")] = dict(layers=len(b["layers"]), conn=conn, area_mm2=round(area),
                                                 area_per_conn=round(area / max(conn, 1), 1), inner_zones=zin)
json.dump(out, open("runs/builder/e155/facts.json", "w"), indent=1)
for k, v in sorted(out.items(), key=lambda kv: kv[1]["area_per_conn"]):
    print(k[:34], v["layers"], v["conn"], v["area_per_conn"], v["inner_zones"])
