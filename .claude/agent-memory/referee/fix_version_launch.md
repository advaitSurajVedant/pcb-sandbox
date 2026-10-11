---
name: fix-version-launch
description: How the launch step of a fix version of the frozen router went (fr-keepout-v22 under e6, pcb-fq8p step 1): prep.py to copy, the one-block rule layout in bar_pairing prereg, the RELEASES guard now that p1 is the last line, and what step 2 still needs
metadata:
  type: project
---

Launch step of a candidate that is the champion's command plus one switch (fr-keepout-v22, 2026-10-11): 30 tool
calls. Copy runs/referee/fr-keepout-v22-e6/prep.py (`plan`, then `one`): it writes the run spec and the aa_runs.py
plan, asserts that the spec differs from the champion's A/A spec only in id, run, version, note and the switch, and
runs one TREATED board in a worktree at the release commit with router/ at the registering commit.

**Why:** the run log and the row do not hold the command line, so nothing in a stored run says the switch was on.
The witness is an artifact the switch changes: here the smallest untyped `(clearance N)` of the board's stored
fr-work/board.dsn (210 with the switch, 152.4 in v21's aa1). The fastest board would not have exercised the switch.

**How to apply:**
- Pick the one-board check from the boards the change reaches, and compare the artifact with the champion's stored
  one. Keep the board's tiers out of the printed line (record file only) when the rule draft is the only thing
  written so far.
- Guard "no newer release": eval/RELEASES ends with p1 (the placement scorer beside e6). Take the newest line
  matching e<N>, not the last line; runs/referee/e6-aa/make_plan.py and joint-search-v1-e6/prep.py still assert on
  the last line and fail as they are. See [[p1-scorer-release]].
- bar_pairing.py prereg takes two bead layouts: "PAIRING, fixed here" + "RE-RUN RULE, fixed here" + "Step 2 (this
  referee step", or one block "RULE, fixed here" ... "REPORT (" with a bullet "- Re-run set, fixed now" (the bullet
  becomes the re-run text). A bead with neither stops the tool: extend the layout, never retype the rule.
- bar_pairing.py changed is the two-sided rule (a, b, c). A bead that fixes the re-run set (named boards plus falls
  only) needs its own list mode before a re-run row is read. See [[bar-pairing-rerun]].
- tools/gpu-run checks only eval/ and router/ against the base commit: an edit under scoreboard/tools/ in the launch
  step does not block the launch. Dev-v2 + dev under e6 took 4996 s + 1009 s in aa1. See [[gpu-run-detached-eval]].
