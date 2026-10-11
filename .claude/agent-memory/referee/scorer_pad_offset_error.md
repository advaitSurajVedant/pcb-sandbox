---
name: scorer-pad-offset-error
description: eval/geom.py ignores a pad's drill offset, so own_checks raises false eval_net_mismatch; boards and stored rows touched; how it was measured (pcb-t83)
metadata:
  type: project
---

The released scorer (e6, and e5 before it) centres a pad's copper on the hole: geom.pads() never reads
`(drill ... (offset dx dy))` and Pad.contains() has no offset. KiCad's copper is at position + offset turned by the
pad angle (same sense as geom.transform; equals pcbnew's ShapePos on the two pads checked). Measured 2026-10-11,
pcb-t83: runs/referee/pad-offset/table.md. Open until a release fixes it; no fix or request was written in that step.

**Why:** a track end of another net in the strip the model covers but the copper does not gets a false
eval_net_mismatch: T3 +1 per item, the copper is deleted, T2 can fall, clean is lost. T1 and P0 are not touched
(P0's pad boxes come from pcbnew's PAD.GetBoundingBox, which carries the offset).

**How to apply:**
- Boards with offset pads: PWRmeter_PWMeter (place-v1, U1.2), prog-cc-100mA and badge2016_Badge_init (dev-v2).
  An eval_net_mismatch on one of them is suspect: check the named pad with
  runs/referee/pad-offset/kicad_pad.py (system python, a copy of the board) before reading the row as a router fault.
- Stored rows carrying the false flag: prog-cc in fr-keepout@v21-e6-aa1, aa2, aa3 (v21's e6 bar inputs) and in the
  e5 rows v20-e5, v20-e5-rr, v21-e5, v21-e5-rr. A fix changes those rows, so the bar on prog-cc.
- Scan every row file with a script (runs/referee/pad-offset/rows.py), not a jq over the runs someone names: the
  lead's jq found 1 of the 3 rows.
- `python -m eval.metrics <input> <routed>` prints a trimmed detail (deleted_copper, error, error_types, required,
  unconnected_legal): no unconnected_raw, no own_checks. For the open count before deletion call drc.run from a
  script.
- Bash refuses an argument shaped a=b=c (reads as an assignment): pass positional arguments. See
  [[bash-permission-check]].
- A step with a tool-call cap: the closing work costs 6 to 8 calls (table, note + close, handoff, memory file,
  Read + Edit of MEMORY.md, checklist). Stop measuring that early; pcb-t83 went 2 over its 40.
