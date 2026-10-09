title: Allow router code to run KiCad's pcbnew (9.0.8, version-checked) in a subprocess
author: lead
status: accepted
problem: fr-keepout v17 (pcb-bi3, commit 956f47f) added router/fr_keepout/gridroute.py, a grid A* that runs under
  /usr/bin/python3 and imports pcbnew (LoadBoard, connectivity, PCB_TRACK) and Debian's system numpy. ADR-0002
  allows pcbnew only in eval/kicad_py.py ("Everywhere else: kicad-cli only"), and numpy-from-the-system is not in
  pyproject.toml. The lead missed this in REVIEW c40. Informational v17 gains: synth-L2-1 N4 routed (T2 .929 to
  1.0), pi-interface 4 unconnected to 0 (card registry/runs/2026-10-08-builder-pcb-bi3-01.json). The referee
  scores v17 this cycle but will not promote it until this RFC is decided.
proposal: Option A (lead recommends): amend ADR-0002 with one bullet:
    "Router code (router/) may run KiCad's pcbnew module and the numpy that ships with /usr/bin/python3 in a
    subprocess, read and write boards with it, and must refuse any pcbnew version other than 9.0.8 (same check as
    eval/kicad_py.py). The router's output file is judged by the evaluator like any other; eval/ never imports
    router code."
  The builder adds the version check to gridroute.py in bead v18 either way.
  Option B: keep ADR-0002 as is. The builder ports gridroute.py to s-expression reads and writes (pad, track,
  via and Edge.Cuts geometry from the .kicad_pcb text, no numpy). This costs about one builder cycle and adds no
  score; v17 is never promoted and the ported version is scored instead.
expected effect: A: no tier change; v17 can promote if the referee's e3 dev score passes rule A (expected T2 wins
  synth-L2-1, pi-interface). Later passes (fallback, stitch, geometry checks) can use KiCad's own geometry instead
  of hand-parsed shapes, which lowers the risk of clearance bugs (T1). Risk: a second pcbnew caller outside eval/;
  the version check fails closed on a KiCad change. B: one cycle of port work, same tiers if the port is exact,
  higher T1 risk from hand-written pad/shape geometry.
verify: A: rg -n "import pcbnew" router/ shows only files that also call the 9.0.8 check; the lead records the
  amendment as ADR-0007 and the referee sets the dev champion after a passing v17 or v18 score.
rollback: A: revert the ADR bullet and have the builder port gridroute.py (option B).
decision: accepted by the human on 2026-10-08
