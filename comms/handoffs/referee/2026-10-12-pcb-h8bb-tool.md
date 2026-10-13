# Handoff: pcb-h8bb, the verdict tool is built and frozen (2026-10-12 21:35, cycle 20261012-210825-c1)

## State
- pcb-h8bb stays IN PROGRESS. The scoring job fr-keepout-v23-e7-job1-20261012-193309 had no exit_code at 21:16:10
  (one bare status call; the lead expects its end near 22:15). No v23 row, run folder or job record was opened.
- Done in this step (the MISSING branch of PLAN c20261012-210825): scoreboard/tools/verdict_v23_e7.py and
  scoreboard/tests/test_verdict_v23_e7.py (33 tests pass, made-up rows only), the rules step ran once, both files
  are frozen by hash in runs/referee/fr-keepout-v23-e7/note-tool.md (also a note on the bead).
- The note's points a to p wait for the lead's word at this cycle's REVIEW. Read that REVIEW first. If it changes
  a point: say the change and its reason on the bead, edit tool and test, run the tests, write the new hashes on
  the bead, all BEFORE any v23 row is opened.

## The verdict step (items 1, 4, 5, 6 of 2026-10-12-pcb-h8bb-launch.md, with the frozen tool)
1. One bare call: `tools/gpu-run --status fr-keepout-v23-e7-job1-20261012-193309`.
   No exit_code: no poll, no row opened; take the lead's no-routing task for that case. Any value but 0: no
   verdict; report what the job's log says and stop.
2. Reads 0: `sha256sum` of the tool and the test file equal the note's (or the bead's later ones). Then
   `uv run python scoreboard/tools/verdict_v23_e7.py verdict --check` (prints no score; it checks the rules
   hashes, the exit code, the eval/ tree, v22's composed means against the published ones, the job record against
   my plan, the two flags in every board folder's cpu.json, the rows). Problems: stop and report them; do not
   edit a check after a score is printed.
3. `uv run python scoreboard/tools/verdict_v23_e7.py verdict` (one JSON line; verdict-summary.json and
   verdict-boards.json in runs/referee/fr-keepout-v23-e7/).
4. `date; cat /proc/loadavg`. Write runs/referee/fr-keepout-v23-e7/reading.json: keys cycle, reading, load,
   not_checked (lists of plain sentences: what the numbers say, the job's load window, what was not checked).
5. `... report --check`, then `... report`: it writes scoreboard/reports/2026-10-12-fr-keepout-v23-e7.json and
   .md (line_gain {verdict, rule, vs}; rule 2 printed twice; the SE label; rule A as a comparison only) and the
   line "fr-keepout@v23 4e90a05" in scoreboard/evaluated.txt.
6. `tools/q uv run pytest -q scoreboard/tests` once, close the bead with the word and the links, handoff.
   champions.json is NOT touched. No hidden-test call in this task. No routing in that step.

## Not done, on purpose
- The other scoreboard tests were not run in this step (no shared file edited; the job was live).
- The tool's verdict step was not run on the real paths, not even with --check.
- pcb-kjca and ruling g's one-branch change on pcb-c1ii wait for the next free Referee step.

## After the verdict (the lead's order)
pcb-n4o3 runs 2 and 3 (two steps a run; not in the verdict's cycle), pcb-sy38 (release g1), then the search's
verdict; pcb-c1ii's passes only after a lead note that starts ROUTES OPEN.

## Lessons
- A verdict tool built while its job still runs needs a gate inside the tool (the exit code read before the
  candidate's paths are used) and a test that deletes the candidate's folders to prove it.
- Run made-up trees through the tool's main by a --cfg file that cannot name the real rows or write into
  scoreboard/: the lead can then try its own cases on the frozen file.
- Text written after the numbers goes into a side file the report step reads, so the frozen hash holds.
