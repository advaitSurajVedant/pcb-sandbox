---
name: section6-g1-tool
description: How section 6 (promote / reject / inconclusive) is read under comparison release g1 on a placement suite with scoreboard/tools/decide_place_suite_g1.py (cfg file, rules step, control of the grid against itself), the step-1 result on place-v2 of 2026-10-13, and what step 2 still has to do for joint-search-v2
metadata:
  type: project
---

Section 6 under release g1 on a placement suite is read with `scoreboard/tools/decide_place_suite_g1.py` (pcb-r7bm;
built and frozen 2026-10-13 09:15, tool sha256 5c5fd0b8). One cfg file a reading: `rules --cfg` (writes the report's
head, records the sha256 of head, cfg and tool, opens no row), `run --cfg`, `run --cfg --check`. decide() is g1's
from git (eval/compare.py at 4507179, blob c6d013aa, GATE "g1"), so no tree guard is needed. Never edit the place-v1
tool `decide_place_v1_e7.py` (e7's record): see [[place-section6-gate]].

- **Modes:** `control` (A = B = the bar file's runs; files written whatever it shows, exit 3 when it fails) and
  `candidate` (on a role-dev suite the cfg must name a passed control of the same suite, bar sha256 and tool sha256).
  `counts_by`: `run_reports` (place-v2 runs, through gain_place_suite_e7.runs_of unchanged) or `composed_record`
  (place-v1's composed e7 files; a re-run of a few boards goes under `partial_runs`).
- **Step 1 result (place-v2 control):** REJECT through condition 1 alone, as the lead's F6 foresaw; conditions 2, 4, 5
  hold, 3 fails. Condition 1 fails on the grid's own rows on 13 boards (10 no-fit + 3 with shorts:
  NavigationThing, VariableGainAmplifier_AnalogFrontEnd, avr_frs_shield). Always clean for the grid: 2 boards
  (Prototyping_Workshop_Prototyping_PCB, kitspace_Potentiometer_mount_16LED), so condition 4 rests on two boards;
  clean_left_out: bypass_crossmix. Report scoreboard/reports/2026-10-13-place-v2-section6-g1-control.{md,json};
  recount runs/referee/pcb-r7bm/verify.py (12 checks).
- **Step 2 (open):** two candidate cfgs for joint-search-v2 (place-v2 role dev with `control`; place-v1 role guard,
  the -rr run as partial unless the lead says first run only), both rules steps before either run, then a SEPARATE
  small composer file for the one report (the tool must stay unedited: an edit = a new control). Handoff:
  comms/handoffs/referee/2026-10-13-pcb-r7bm-step1.md. A later order adds a cfg for joint-search-v3.

**Why:** a promotion of a placement or search version needs g1's section 6 on place-v2 (decides) with place-v1 as the
guard; the champion's own rows fail condition 1, so a control first shows the tool's words on A = B.
**How to apply:** a new candidate = new cfg files, never a copy of the tool. Before the tool's hash is recorded, try
the file checks on the other suite with `--out` into runs/referee/<task>/dry/ (reads the real tree, writes there).
Test counts: pytest's addopts already hold -q, so `-q` prints no count; use `-v ... | tail -1`. The "509 scoreboard
tests" of earlier reports = 508 passed + 1 skipped; since this step 535 = 534 + 1. A python heredoc with braces and
quotes is refused: write the script to a file first. Step 1 took 27 calls. Related: [[place-suite-verdict-tool]],
[[rule-a-null-champion]], [[g1-release-steps]].
