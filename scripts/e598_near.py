import json, re, math
B = "runs/e597loop/out/"
def parts(p):
    t = open(p).read()
    out = {}
    for m in re.finditer(r'\(footprint "[^"]*"(.*?)(?=\n\t\(footprint |\Z)', t, re.S):
        s = m.group(1)
        a = re.search(r'\(at ([-\d.]+) ([-\d.]+)', s)
        r = re.search(r'\(property "Reference" "([^"]+)"', s)
        n = len(re.findall(r'\(pad "', s))
        if a and r:
            out[r.group(1)] = (float(a.group(1)), float(a.group(2)), n)
    return out
rows = []
for b, al in {"kitspace_USB-C-Screen-Adapter-LDR6023SS": ["RECORD-r0", "C006-r0", "C012-r0", "C014-r0"],
              "FlashProgrammer_flash_programmer": ["RECORD-r0", "OWN-r0", "C007-r0"]}.items():
    for a in al:
        d = B + b + "/" + a
        p = parts(d + "/placed.kicad_pcb")
        j = json.load(open(f"runs/e598/{b}/{a}/autopsy.json"))
        for o in j["list"]:
            if not isinstance(o, dict):
                continue
            pos = o["a"]
            if not pos:
                continue
            near = sorted((round(math.hypot(x - pos[0], y - pos[1]), 1), r, n) for r, (x, y, n) in p.items()
                          if math.hypot(x - pos[0], y - pos[1]) <= 5)
            rows.append({"board": b[:8], "arm": a, "net": o.get("net"), "cause": o.get("class") or o.get("cause"),
                         "len": o.get("length"), "at": pos,
                         "near_small": [f"{r}({n}p)@{dd}" for dd, r, n in near if n <= 8],
                         "near_big": [f"{r}({n}p)@{dd}" for dd, r, n in near if n > 8]})
json.dump(rows, open("runs/e598/rows.json", "w"), indent=1)
with open("runs/e598/table.md", "w") as f:
    f.write("| board | arm | net | cause | at | small parts <=5mm | big parts <=5mm |\n|-|-|-|-|-|-|-|\n")
    for r in rows:
        f.write(f"| {r['board']} | {r['arm']} | {r['net']} | {r['cause']} | {r['at']} | {' '.join(r['near_small'])} | {' '.join(r['near_big'])} |\n")
print(len(rows))
for r in rows[:3]:
    print(r)
