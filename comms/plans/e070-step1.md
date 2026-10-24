# E070 step 1: do crossed buses explain placement losses? Then turn parts so buses run straight

Read first: `python3 tools/lab.py exp show E070` (idea, change, check). Budget: 4 builder steps; this is step 1.

Already tried (pre-8.0, E039, 2026-10-15): placement-v13 `--group-lineup` (router/place/group_lineup.py,
tests/test_group_lineup.py): the smaller part of each connection group tries 4 turns and slides to cut crossings. On
the older placer it moved a part on only 2 of 6 target boards and was never scored. New here: (1) measure first whether
crossed buses explain losses at all, (2) on the champion joint-search-v5, (3) routed and compared. Reuse that code if it
fits; if not, say why in the handoff.

Inputs
- Suite: eval/suites/place-v2.json (35 boards). Champion placement: joint-search-v5 (router/candidates/joint-search.json;
  if the file now holds another version, take the command from its registration commit: `git log --oneline --
  router/candidates/joint-search.json`, then `git show <commit>:router/candidates/joint-search.json`).
- Bar rows: the Referee's e11 place-v2 run of joint-search-v5 with Router v37 inside
  (scoreboard/reports/e11-bar-place-v2-js5-pin37.md names its run dir under runs/eval/): clean 19 of 35.

PART 1 (informational, at most a third of the step): scripts/e070_crossings.py
- For each board, in our placed board from the bar run: a bus = two parts joined by 3 or more signal nets (not power or
  ground). Crossings = pin pairs whose order along part A is reversed along part B (project both parts' pins on the line
  between the part centres; count inversions).
- The same on the designer's placement if our data has one (check the starter and the source board first; if none, say
  so and compare unclean boards against clean boards instead).
- Write runs/builder/e070/crossings.json; print at most 20 lines: board, clean in bar run, buses, crossings ours,
  crossings designer.
- STOP RULE: if fewer than 3 of the bar run's unclean boards have more crossings than the designer's (or, without
  designer placements, more crossings per bus than the clean boards' median), stop here: put the table in the handoff;
  the lead stops E070.

PART 2: opt-in switch `--bus-turns` after joint-search-v5
- For each bus, the part with fewer pins (never a part the starter fixes) tries its 4 turns on the same side; keep the
  turn with the fewest crossings that stays legal (no overlap, inside the outline, keepouts kept) and keeps total
  wire length (HPWL) within +5%.
- Off = byte-identical placement: a test in tests/.

PART 3: informational route, only on the boards the switch changed
- Route both the off and the on placement of each changed board with Router v40's command (router/candidates; the
  Freerouting step is frozen: no settings changes), score with the e11 scorer. Off rows are the control.
- If that does not fit in a foreground call, write the job script now and give the exact `tools/gpu-run ...` command
  in the handoff for a launch step.

Done when: the crossings table and the stop-rule answer are in the handoff; if going on, the switch with its off-equal
test, and either the informational on/off rows on the changed boards or the exact launch command.

Gate to register (step 2 or 3): on the changed boards, on gains 1+ clean against off, loses 0, illegal placements 0 ->
register bus-place-v1 (`lab.py version add`, the brief says how); the Referee then scores it on place-v2 against
joint-search-v5.
