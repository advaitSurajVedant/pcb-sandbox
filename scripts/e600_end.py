import json, math
import pcbnew
D = "runs/e580/out/r1/"
rows = json.load(open("runs/e600/rows.json"))
out = []
cache = {}


def pads(b):
    if b not in cache:
        bd = pcbnew.LoadBoard(D + b + "/placed.kicad_pcb")
        cache[b] = {(fp.GetReference(), p.GetNumber()): (p.GetPosition().x / 1e6, p.GetPosition().y / 1e6)
                    for fp in bd.GetFootprints() for p in fp.Pads()}
    return cache[b]


def split(s):
    r, rest = s.split(".", 1)
    return r, rest.split("(")[0], int(rest.split("(")[1][:-2])


for r in rows:
    if r["layout"] != "ours" or not r["board"].startswith(("Variable", "iCE40")):
        continue
    dd = pads(r["board"])
    a, b = split(r["a"]), split(r["b"])
    ours = r["dist_a_to_b"]
    des = math.hypot(*[x - y for x, y in zip(dd[(a[0], a[1])], dd[(b[0], b[1])])])
    small = [e for e in (a, b) if e[2] <= 8]
    out.append({"board": r["board"][:8], "net": r["net"], "a": r["a"], "b": r["b"], "ours_mm": ours,
                "designer_mm": round(des, 2), "delta": round(ours - des, 2), "small_ends": [e[0] for e in small]})
json.dump(out, open("runs/e600/endpart.json", "w"), indent=1)
with open("runs/e600/table.md", "a") as f:
    f.write("\n## end-part distance (small end part pin to partner pin), ours v designer layout\n| board | net | A | B | ours mm | designer mm | delta | small ends |\n|-|-|-|-|-|-|-|-|\n")
    for o in out:
        f.write(f"| {o['board']} | {o['net']} | {o['a']} | {o['b']} | {o['ours_mm']} | {o['designer_mm']} | {o['delta']} | {' '.join(o['small_ends'])} |\n")
for o in out:
    print(o["board"], o["net"], o["ours_mm"], o["designer_mm"], o["delta"], o["small_ends"])
