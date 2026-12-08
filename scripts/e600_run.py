import subprocess, os, json, math, sys
import pcbnew

REC = "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2/"
D = "runs/e580/out/r1/"
E97 = "runs/e597loop/out/"
BOARDS = {
    "kitspace_USB-C-Screen-Adapter-LDR6023SS": E97 + "kitspace_USB-C-Screen-Adapter-LDR6023SS/RECORD-r0/",
    "FlashProgrammer_flash_programmer": E97 + "FlashProgrammer_flash_programmer/RECORD-r0/",
    "LiPoSensor_lipo_sensor": REC + "LiPoSensor_lipo_sensor/",
    "VariableGainAmplifier_AnalogFrontEnd": REC + "VariableGainAmplifier_AnalogFrontEnd/",
    "iCE40-IO_ICE40-IO_Rev_A": REC + "iCE40-IO_ICE40-IO_Rev_A/",
}


def autopsy(d, o):
    os.makedirs(os.path.dirname(o), exist_ok=True)
    if not os.path.exists(o):
        r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", d + "routed.kicad_pcb", "--input",
                            d + "placed.kicad_pcb", "--json", o], capture_output=True, text=True)
        if r.returncode:
            print("FAIL", d, r.stderr[-200:])
    return json.load(open(o))["list"]


def pads(path):
    b = pcbnew.LoadBoard(path)
    out = []
    for fp in b.GetFootprints():
        n = fp.GetPadCount()
        for p in fp.Pads():
            pos = p.GetPosition()
            out.append((pos.x / 1e6, pos.y / 1e6, fp.GetReference(), p.GetNumber(), n, p.GetNetname()))
    parts = {fp.GetReference(): (fp.GetPosition().x / 1e6, fp.GetPosition().y / 1e6, fp.GetPadCount())
             for fp in b.GetFootprints()}
    return out, parts


def nearest(pl, pos, net):
    c = [p for p in pl if p[5] == net] or pl
    return min(c, key=lambda p: math.hypot(p[0] - pos[0], p[1] - pos[1]))


rows = []
for b, ours in BOARDS.items():
    for layout, d in (("designer", D + b + "/"), ("ours", ours)):
        lst = autopsy(d, f"runs/e600/{b}/{layout}.json")
        pl, parts = pads(d + "placed.kicad_pcb")
        for o in lst:
            if not isinstance(o, dict) or not o.get("a"):
                continue
            pa, pb = nearest(pl, o["a"], o["net"]), nearest(pl, o["b"], o["net"])
            rows.append({"board": b, "layout": layout, "net": o["net"], "cause": o.get("class"),
                         "len": o.get("length"), "a": f"{pa[2]}.{pa[3]}({pa[4]}p)", "b": f"{pb[2]}.{pb[3]}({pb[4]}p)",
                         "ea": pa[2], "eb": pb[2], "pa": [pa[0], pa[1]], "pb": [pb[0], pb[1]],
                         "dist_a_to_b": round(math.hypot(pa[0] - pb[0], pa[1] - pb[1]), 2),
                         "ca": [parts[pa[2]][0], parts[pa[2]][1]], "cb": [parts[pb[2]][0], parts[pb[2]][1]]})
json.dump(rows, open("runs/e600/rows.json", "w"), indent=1)
with open("runs/e600/table.md", "w") as f:
    f.write("| board | layout | net | cause | len | end A | end B | pin-to-pin mm |\n|-|-|-|-|-|-|-|-|\n")
    for r in rows:
        f.write(f"| {r['board'][:12]} | {r['layout']} | {r['net']} | {r['cause']} | {r['len']} | {r['a']} | {r['b']} | {r['dist_a_to_b']} |\n")
print(len(rows))
