---
name: v39-screen-prep
description: pcb-50m7 LAUNCHED 10-22 05:42 (job e11-v39-r1-20261022-054211, ends ~07:35), task deferred; NEXT report = frozen check, screen_e11.py cfg, word_v39.py, then the pcb-16b5 branch
metadata:
  type: project
---
Cycle 20261022-045207: prepared before any v39 row: make_plan.py plan|gate (gate refuses while any runs/jobs/*/ with
role referee lacks exit_code), screen_v39.json for screen_e11.py (72bcd9fc), word_v39.py = the lead's pre-rules
applied AFTER the tool's word (Horticulture excused only if pour log nothing kept + 0 added zones; 4_digit excused).
Cycle 20261022-051641: placement job ended exit 0; frozen 7 OK; gate ok; bare launch 05:42; pcb-l0hq queued
(undefer + in_progress), its read NOT started in the launch step (lead's rule).

**Why:** a step with a running job can still freeze the next launch's plan and the report's rules, so the launch
step is one gate + one bare launch, and the rules provably precede the rows. aa_runs swaps router/ to the plan's
router commit, so builder edits after the pin (v40) never reach the run.
**How to apply:** report step: `sha256sum -c runs/referee/pcb-50m7/frozen.sha256` FROM THE REPO ROOT (paths are
repo-relative), screen_e11.py cfg, word_v39.py. GAIN + v40 registered -> pcb-16b5 runs instead of confirms
(bd dep remove pcb-16b5 pcb-50m7; 16b5 in_progress; defer 50m7); NO GAIN -> close 50m7 (unblocks 16b5).
Related: [[pin37-move]], [[e11-record-v38-prep]].
