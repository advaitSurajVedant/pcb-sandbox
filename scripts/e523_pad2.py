import sys
from pathlib import Path
sys.path.insert(0, '.')
from router.fr_keepout import rules as R
from eval import sexpr
E = Path("runs/eval/fr-keepout@v68-e14-c1/dev-v2-rs2")
for key in ("mppt", "OpenHardwareExG", "ThinkerShield", "AmpOne", "P8000", "pwm-2420"):
    d = [p for p in E.glob("*") if key in p.name][0] / "s0"
    text = (d / "fr-work" / "board.dsn").read_text(errors="replace")
    dflt = R.default_clearance_um(text)
    tree = sexpr.parse_file(d / "input.kicad_pcb")
    items, info = R.pad_clearance_items(tree, dflt, {"F.Cu": "x"}, 0)
    print(key, dflt, info, len(items))
    n = 0
    for fp in sexpr.children(tree, "footprint"):
        for p in sexpr.children(fp, "pad"):
            c = sexpr.find(p, "clearance")
            if c is not None and float(c[1]) * 1000 > dflt + 1e-6 and n < 4:
                n += 1
                print("  ", p[1], sexpr.find(p, "size"), c[1], sexpr.find(p, "net"), p[2], p[3])
