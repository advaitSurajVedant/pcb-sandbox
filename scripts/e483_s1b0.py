"""E483 s1b step 0: ORIGINAL KK0/KK1/KK2 polylines on E478's per-stretch layers; hop via per net = nearest point of its own polyline to the hop spot.
Writes data/trunks-e483b/<key>.json (no job). Then run scripts/e483_run481b.py."""
import pathlib
R = pathlib.Path(__file__).resolve().parent.parent
src = (R / 'scripts/e483_s1.py').read_text()
src = src.replace("R = pathlib.Path('.')", "R = pathlib.Path(%r)" % str(R))
src = src.replace("    LANE[n] = offset(C, 0) if k == 1 else offset(C, sg * PITCH * (1 if k == 0 else -1))", "    LANE[n] = list(poly[n])")
src = src.replace("    LANE[n] = dedupe(pts)", "    LANE[n] = list(poly[n])")
src = src.replace("        tgt = (q[0]+off*nx, q[1]+off*ny)", "        tgt = tuple(h['xy'])")
src = src.replace("data/trunks-e483", "data/trunks-e483b").replace("runs/builder/e483/s1_plan.json", "runs/builder/e483/s1b0_plan.json")
exec(compile(src, 'e483_s1b0', 'exec'))
