"""E584 step3: parts whose pose differs from E581 picked layout, per arm."""
import importlib.util, json, math
sp = importlib.util.spec_from_file_location("p", "scripts/e583_paired.py")
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
EXG = "OpenHardwareExG_Shield_OpenHardwareExG_Shield"
arms = [("bobc-turned", "bobc_matrix_clock"), ("exg-u1-ours", EXG), ("exg-u1-near", EXG)]


def cen(fp):
    n = len(fp["pads"])
    if not n:
        return fp.get("x", 0.0), fp.get("y", 0.0)
    return sum(p[1] for p in fp["pads"]) / n, sum(p[2] for p in fp["pads"]) / n


out = {}
for a, b in arms:
    base = m.footprints("runs/e581/out/r1/%s/placed.kicad_pcb" % b)
    new = m.footprints("runs/e584/out/%s/placed.kicad_pcb" % a)
    mv = []
    for r, f in new.items():
        g = base.get(r)
        if not g:
            mv.append((r, "missing"))
            continue
        (x1, y1), (x2, y2) = cen(f), cen(g)
        d = math.hypot(x1 - x2, y1 - y2)
        if d > 0.05 or f["rot"] != g["rot"] or f["side"] != g["side"]:
            mv.append((r, round(d, 2), g["rot"], f["rot"]))
    out[a] = {"n": len(new), "moved": len(mv), "list": mv[:15]}
    print(a, len(new), "moved", len(mv), mv[:8])
json.dump(out, open("runs/e584/moved.json", "w"))
