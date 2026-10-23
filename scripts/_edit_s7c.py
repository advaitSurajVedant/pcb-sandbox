p="router/bundle_core/draw.py"
s=open(p).read()
s=s.replace("def draw(d, ribbons, grid, placed, conns, astar_stubs=True, direct=True, free_room=True):","def draw(d, ribbons, grid, placed, conns, astar_stubs=True, direct=True, free_room=True, exits=()):")
s=s.replace("""in {ln["conn"] for ln in lanes}]
            gone = frees_room""","""in {ln["conn"] for ln in lanes}]
            todo += list(exits)  # connections left to Freerouting: only checked that they keep a way out
            gone = frees_room""")
open(p,"w").write(s)
p="router/bundle_core/core.py"
s=open(p).read()
s=s.replace("r[\"placed\"], d[\"conns\"])","r[\"placed\"], d[\"conns\"], exits=nd)")
open(p,"w").write(s)
