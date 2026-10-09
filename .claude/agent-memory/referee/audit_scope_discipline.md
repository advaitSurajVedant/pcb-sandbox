---
name: audit-scope-discipline
description: For audit beads, fill the report from existing data before any new run; one cap already hit (pcb-2rk 61 turns, 32 runs). Also: eval own_checks treats all vias as *.Cu (pcb-a69)
metadata:
  type: feedback
---
Audit beads: write the report table from the JSONs already on disk first, then at most the runs the lead names,
one per Bash call. Classify losses with single-type "saved_if_kept" plus one joint what-if; call what does not
separate "joint" instead of running more variants.

**Why:** pcb-2rk hit max turns (61, about 3 USD) after about 32 board runs (6 variants per board) and never
filled the report. The second try finished in about 25 turns by reading the existing data first.

**How to apply:** any referee investigation with "per board" tables. Use a summarizer script that writes a
_table.json / _detail.txt file and prints one line per variant (see runs/referee/ref_audit_table.py).

Known evaluator gap found there: geom.layers_of(via) returns ('*.Cu',) for blind/micro vias too, so
own_checks flags eval_net_mismatch on micro vias under pads of other layers (bead pcb-a69, needs a release).
Harvest T2 of a KiCad 5 reference without its migrated .kicad_pro is meaningless (Default clearance 0.2 mm).
See [[kicad-cli-drc-quirks]].
