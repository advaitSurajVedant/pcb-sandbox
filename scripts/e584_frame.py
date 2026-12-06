"""E584: footprint origin/rot/side of given refs, ours (E581) v designer (E580), same board frame check."""
import importlib.util, sys
sp = importlib.util.spec_from_file_location("p", "scripts/e583_paired.py")
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
board, refs = sys.argv[1], sys.argv[2].split(",")
o = m.footprints(f"runs/e581/out/r1/{board}/placed.kicad_pcb")
d = m.footprints(f"runs/e580/out/r1/{board}/placed.kicad_pcb")
for r in refs:
    a, b = o.get(r), d.get(r)
    print(r, [round(a[k], 2) if isinstance(a[k], float) else a[k] for k in ("x", "y", "rot", "side")] if a else None,
          [round(b[k], 2) if isinstance(b[k], float) else b[k] for k in ("x", "y", "rot", "side")] if b else None)
