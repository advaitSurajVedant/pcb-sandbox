---
name: v40-screen
description: pcb-16b5 LAUNCHED 10-22 07:50 (job e11-v40-r1-20261022-075056, ~2 h+), task deferred; NEXT report = frozen check, screen_e11.py screen_v40.json, word_v40.py
metadata:
  type: project
---
Cycle 20261022-073724-c1: v40 (da9944fc = v39 cmd + --retry-left) prepared and launched in ONE step, before v39's
word (the lead: both v39 words lead to v40's screen). Prep in runs/referee/pcb-16b5/ copied from pcb-50m7 (only the
router commit, NEW switch, ids, PREV_JOB changed). word_v40.py's carrying rule = the lead's A (wavegen AND hm-mod
clean) or B (mppt clean + accepted added pour) plus the frozen tool's C (gained >= 2); excusal reads the summary
line's "retry" list: first entry with "k" = attempt 1 entered the loop (unclean by the router's own score).

**Why:** v40's _retry logs attempt 1's score nowhere; only the loop's entries show it was unclean, so the rule had
to be written from the router code (git show da9944fc:router/fr_keepout/__main__.py, _retry) before rows existed.
**How to apply:** report step from repo root: `sha256sum -c runs/referee/pcb-16b5/frozen.sha256`, then
`uv run python scoreboard/tools/screen_e11.py runs/referee/pcb-16b5/screen_v40.json`, then word_v40.py (--dry first).
GAIN -> one plan r2+r3 in this task; NO GAIN -> line_gain no + evaluated line written by the script.
pcb-50m7 (v39's word) comes first; if v39 GAIN, v40's run replaces v39's confirms. Related: [[v39-screen-prep]].
