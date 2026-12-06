"""E584: REF**_2 in the exg-u1-des arm: pose, fixed?, pad box v U1's; control sha v picked."""
import importlib.util, json, hashlib
sp = importlib.util.spec_from_file_location("p", "scripts/e583_paired.py")
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
V = "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2/OpenHardwareExG_Shield_OpenHardwareExG_Shield/"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:10]
print("control sha", sha("runs/e584/arms/exg-u1-ours/placed.kicad_pcb"), "picked", sha(V + "placed.kicad_pcb"))
fx = json.load(open(V + "place/fixed.json"))["fixed"]
print("REF**_2 fixed:", [x for x in fx if x["ref"].startswith("REF")])
for name, f in (("des-arm", "runs/e584/arms/exg-u1-des/placed.kicad_pcb"), ("designer", "runs/e580/out/r1/OpenHardwareExG_Shield_OpenHardwareExG_Shield/placed.kicad_pcb")):
    fp = m.footprints(f)
    for r in ("REF**_2", "U1"):
        if r in fp:
            xs = [p[1] for p in fp[r]["pads"]]; ys = [p[2] for p in fp[r]["pads"]]
            print(name, r, round(fp[r]["x"], 2), round(fp[r]["y"], 2), fp[r]["rot"], "pads x", round(min(xs), 2), round(max(xs), 2), "y", round(min(ys), 2), round(max(ys), 2))
