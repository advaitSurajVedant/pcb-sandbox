---
name: scorer-pad-offset-error
description: eval/geom.py ignores a pad's drill offset (false eval_net_mismatch); the patch, its checks against pcbnew, the rows it moves and the open release request (pcb-t83, pcb-vzyj)
metadata:
  type: project
---

The released scorer (e6, and e5 before it) centres a pad's copper on the hole: geom.pads() never reads
`(drill ... (offset dx dy))` and Pad.contains() has no offset. KiCad's copper is at position + offset turned by the
pad angle (PAD::ShapePos; same sense as geom.transform). Measured 2026-10-11: pcb-t83
(runs/referee/pad-offset/table.md), then pcb-vzyj (tests.md, reach.md in the same folder).
State on 2026-10-11: NOT fixed in eval/. The request "Pad model with drill offset: new release or not" is open in
comms/rfc/ (options A new release now = my default, B stay with a known-defect line, C wait for the next release).

**Why:** a track end of another net in the strip the model covers but the copper does not gets a false
eval_net_mismatch: T3 +1 per item, the copper is deleted, T2 can fall, clean is lost. T1 and P0 are not touched
(P0's pad boxes come from pcbnew's PAD.GetBoundingBox, which carries the offset).

**How to apply:**
- Boards with offset pads: PWRmeter_PWMeter (place-v1, U1.2), prog-cc-100mA (16 pads) and badge2016_Badge_init (4)
  on dev-v2; none on dev-v1. An eval_net_mismatch on one of them is suspect until a release takes the patch.
- The patch is ready: runs/referee/pad-offset/geom.patch (+16 -2; Pad.ox, oy, centre()). Rebuild and recheck with
  make_tree.py (copy of eval/ at HEAD under tree/, tools and data linked), cmp_pcbnew.py (system python: 21 pads,
  centre distance 0.0 mm, 32 of 156,282 grid points differ, all within .0027 mm of an oval's edge), reach.py (25
  stored pairs scored by both scorers in 85 s). If eval/geom.py changed since c52137c, make_tree.py stops on its
  exact-match edits: redo them, do not force.
- What the patch moves: only prog-cc in fr-keepout@v21-e6-aa1, aa2, aa3 (T2 .984848 -> 1.0, T3 2 -> 0, deleted
  14 -> 0, clean); v21 dev-v2 mean T2 .950961 -> .951232; floor unchanged; no p1 row; badge2016 and 10 guard boards
  unchanged. Until a release, reports with these boards need the known-defect line (pcb-t83).
- The router imports eval.geom / eval.metrics from the tree it runs in (router/fr_keepout/keepout.py, legalize.py,
  fallback.py; router/search/loop.py calls metrics.own_checks). So after ANY scorer change that touches geom or
  own_checks, scoring stored boards again is not the same as a fresh run on the boards the change reaches: plan
  fresh runs of those boards. Check this before promising "no routing needed" in a release request.
- A copy of eval/ for trying a scorer change: score through a wrapper that puts the copy first on sys.path and
  asserts module.__file__ is inside it (score_one.py); pytest on tree/eval/tests picks the copy up by itself (give
  the copy a test that fails when the released module is loaded).
- Stored p1 rows hold detail.prune_rounds = null where a rescore gives 0: a storage difference, not a scoring one.
- KiCad 9.0.8 reports a track ending inside another net's pad as clearance (+ track_dangling), not as a short:
  T1 stays 0, the copper goes by T3 and deletion. Seen on one canary (reach/canary-src); not looked at further.
- Scan every row file with a script (rows.py), not a jq over the runs someone names: the lead's jq found 1 of 3 rows.
- `python -m eval.metrics <input> <routed>` prints a trimmed detail: for own_checks' first pass call it from a script.
- Bash refuses an argument shaped a=b=c (reads as an assignment): pass positional arguments. See
  [[bash-permission-check]].
- A step with a tool-call cap: closing costs 8 calls (request or table, test notes, bd, handoff, memory file, Read +
  Edit of MEMORY.md, checklist). pcb-t83 went 2 over its 40; pcb-vzyj ended at 37 by writing all scripts in two
  messages and running the three checks in one.
