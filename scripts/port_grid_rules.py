"""pcb-mh3e: one-off port of the screened grid copy into router/fr_keepout (idempotent guard: skips if done)."""
from pathlib import Path

R = Path(__file__).resolve().parents[1]
g = R / "router/fr_keepout/gridroute.py"
if "grid-rules" not in g.read_text():
    s = (R / "scripts/gridroute_x.py").read_text()
    s = s.replace("import os\n", "", 1)
    old = "GRIDX = set(x for x in os.environ.get('GRIDX', '').split(',') if x)  # pcb-2cs8: ARC, HOLE, MASK"
    assert old in s
    s = s.replace(old, "GRIDX = set()  # pcb-mh3e: {'ARC', 'HOLE', 'MASK'} when argument 10 is `grid-rules` (set in main); never from the environment")
    old = "    min_w, clr, edge, budget = (float(v) for v in sys.argv[6:10])\n"
    assert old in s
    s = s.replace(old, old + '    if len(sys.argv) > 10 and sys.argv[10] == "grid-rules":\n        GRIDX.update(("ARC", "HOLE", "MASK"))\n', 1)
    g.write_text(s)
f = R / "router/fr_keepout/fallback.py"
t = f.read_text()
if "GRID_RULES" not in t:
    a = 'GRIDROUTE = Path(__file__).with_name("gridroute.py")\n'
    assert a in t
    t = t.replace(a, a + "GRID_RULES = False  # v23 (pcb-mh3e): `--grid-rules` adds ARC, HOLE and MASK rules to the grid (one extra argument)\n", 1)
    a = 'str(minima.get("min_copper_edge_clearance", 0.3)), str(cap)],\n'
    assert a in t
    t = t.replace(a, 'str(minima.get("min_copper_edge_clearance", 0.3)), str(cap)]\n                               + (["grid-rules"] if GRID_RULES else []),\n', 1)
    f.write_text(t)
m = R / "router/fr_keepout/__main__.py"
t = m.read_text()
if "--grid-rules" not in t:
    a = '    if "--fanout" in a:\n'
    assert a in t
    t = t.replace(a, '    if "--grid-rules" in a:\n        a.remove("--grid-rules")\n        fallback.GRID_RULES = True\n' + a, 1)
    m.write_text(t)
print("ok")
