from pathlib import Path
t = Path("runs/e576/table.md").read_text()
Path("runs/e576/step1.md").write_text("""# E576 step 1: lone needless vias, one-layer re-lay replay (informational)

Lone net = ours vias>0, designer 0, not in a bundle, not power. Re-lay: strip the net, own-finisher maze (hole clearance on,
via cost 1e6 = one layer), MST edges, DRC batch gate (drop nets in new/old bad items). Scripts: scripts/e576_step1.py,
e576_table.py. Rows: runs/e576/rows/, step1.json.

""" + t + """

Total: 435 lone vias, 20 removed (4.6%). Boards with >=25%: 2 (Hillhacks 2 vias, PSLab 1 via: tiny). 0 new opens, 0 new DRC
on every board (gate true).
Blocked: 'no path' dominates (teensy-fx 13 of 22 nets, Aleste 28 of 33, karabas 17 of 18, mppt 15 of 15); 'pad on other
layer' 8 nets (ExG 7, karabas 1). No DRC rejects at the gate.
Caveat: one MST edge order, margins 8/20 mm, no moving of neighbours; a one-layer designer path means neighbours sit differently.

CALL: NO-GO. GO needed >=25% on >=3 boards; got 4.6% overall, 2 boards (3 vias). Step 2 not started. D012 rests on the row half.
""")
