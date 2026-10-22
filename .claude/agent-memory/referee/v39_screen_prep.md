---
name: v39-screen-prep
description: pcb-50m7 WORD DONE 10-22 08:14: "GAIN except the flipper" (mppt gained, Horticulture excused); no r2/r3 (v40 replaces them); task DEFERRED; reopens only if v40 is NO GAIN by a kept retry
metadata:
  type: project
---
Cycle 20261022-075719-c1: frozen 7 OK; screen_e11.py tool word NO GAIN (failed no_lost only), clean 44 vs bar 43
every run; gained mppt-2420-hc (kept +3V3 pour), lost Horticulture (pour kept [], 0 added zones -> excused);
word_v39.py reading "GAIN except the flipper". The lead's override (no confirm runs, v40's screen replaces them) is
recorded by runs/referee/pcb-50m7/next_by_lead.py as key next_by_lead in the report .json/.md. v39 NOT in
evaluated.txt, no line_gain yet.

**Why:** a frozen word script's "Next" can be overridden by a later lead plan; record the override with its own
small idempotent script beside the frozen one, never by editing the frozen file.
**How to apply:** if pcb-16b5's word is NO GAIN by a kept retry, pcb-50m7 reopens for v39's r2/r3 (same plan);
if v40 gains, v39 is likely closed by the lead (ask before writing its evaluated line).
Related: [[v40-screen]], [[pin37-move]].
