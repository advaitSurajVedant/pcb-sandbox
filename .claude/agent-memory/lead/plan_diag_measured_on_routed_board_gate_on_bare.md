---
name: plan-diag-measured-on-routed-board-gate-on-bare
description: Lay step after a blocker diag (E516 s1 free width 69-93% measured on our routed v68 board) → gate own lay on bare board, path source forbids designer file, designer = checker control; autopsy 0 mm designer wire on old-format P8000
metadata:
  type: feedback
---
When a diagnose step measures free width for a bus "along the designer path" on OUR routed board (E516 s1: 69-93%), the
lay step must gate on the BARE board (pads, keep-outs, edge) since the bus is laid before anything else, count crossers
from pins not from plain's wires, keep the designer file out of the lay code (only the checker reads it, as a control
row), and pre-register FITS/PARTIAL/GAP/NONE with the bundles that carry most opens named.
**Why:** substitute builds (E469/E474) and paper gates on plain's wires (E478) misled before; tools/autopsy.py read 0 mm
designer wire on P8000 (old format, unquoted nets), so brief bundle numbers for that board are wrong (RFC 11-12).
**How to apply:** for any own-lay spec, add a 'built from' column, a designer control row through the same checker,
and chain the launch bead behind both the lay and any running job's read bead. Extend budget at spec time, not at the read.
