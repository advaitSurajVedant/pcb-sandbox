---
name: plan-layer-fails-designer-paths-trace-test
description: Planner fixed (E236 fit 105->1/993) but our wire layer laid 7/44 on the designer's own paths ("pops" at 20M) → stop per check, 1-step trace test ALONE/SEQUENCE before any more core work
metadata:
  type: project
---
E236 (10-30): calibrated room made the designer's 24-net copper fit on P8000 (overuse 105 -> 1 of 993 edges), yet guided.py laid 16/44 on our plan and 7/44 on the designer's own paths (6 of 41 bundle wires). Rejects "pops" = the C++ A* (MAXPOPS 20 M, router/core/guided.py) found no path, not a small limit. E217 earlier: other nets' pads block 37 of 54 failed trunks on P8000.

**Why:** the core lost 28 in a row; each round fixed the planner while the layer was never shown to lay a known-feasible plan. An oracle plan (designer paths) splits planner from layer in one step.

**How to apply:** before a core/planner experiment, require the layer to lay the designer's paths (taken straight from segments, no search) one connection ALONE (bar ~90%) and in SEQUENCE; a fail alone = geometry mismatch (clearance, width, via size, grid snap, leftover copper). E237 carries it; next PLAN turns its blocker table into one core fix. See [[plan-planner-fit-test-designer-copper-first]].
