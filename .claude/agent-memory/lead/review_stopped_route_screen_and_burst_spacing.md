---
name: review-stopped-route-screen-and-burst-spacing
description: REVIEW of an early screen made of routes stopped at 140 s (pcb-umd6, NO-SPREAD-ROOM) beside place-v2's first grid run; what the recount found beside the table, and how I mis-timed a load burst
metadata:
  type: feedback
---

When a trial stops routes early and reads a count "at t seconds", recount the values AND run three reads the table does not carry; when I place a load burst in a step, take the step's start from the previous commit.

**Why:** REVIEW c20261011-235515. The builder's 28 values and 14 classes were right, but: (1) 6 of 23 "stopped-140s" routes had Freerouting logs running to about 204 s: the script's stop (killpg of the python start) did not end Java, so leftover routers ran into the next wave; (2) 14 logs ended before 120 s: all finished stages (tail "Successfully saved output file", same as the control's stored logs), so "u120" there is the stage's final count, not a cut reading; (3) the same placement reached pass 10 up to 1.8 times later in a heavier wave, so a wall-clock reading moves with wave composition; (4) one board's control count was 0, so the screen could not read a gain there. None turned the word, which I could say only after a speed-free check. Separately I first wrote "the burst comes about 40 min into each Referee step" from commit times; a step STARTS at the previous commit, and two of the three bursts were in builder steps: the real pattern was about one burst every 2 hours (14:20, 18:30, 21:02, 23:12, 01:12).

**How to apply:**
- Recount script (runs/lead/review-235515/check.py, look.py, look2.py as templates): per log the span from "Auto-routing stage started" to the last line against the stop time; the tail line; X's lowest count at ANY time of both logs beside the control's lowest reading (if never below on both, no speed effect can make a HOLDS).
- At the PLAN of any stopped-route step: spec line "the stop ends the Java process; check: no log line later than the stop + 5 s"; count the boards whose control already reads 0 and make sure the word's consequence does not turn on them; prefer a pass-count reading to a wall-clock one inside a search where trials share CPUs.
- Burst timing: list load.tsv samples above 12 beside `git log --format=%ci` (step = previous commit to its own commit) before writing which step a burst fell in. The code-graph rebuild after every commit is a separate short burst between steps (16.8 three minutes after a commit), see ~/.cache/graphify-rebuild.log.
- A floor run's LOADED limit: my spec let the Referee raise it (largest stored reading + 5 = 21.4); check it was written before wave 1 (plan.json mtime) and whether any wave reads differently at the old number.
- Bash: never `cd` into another folder (the sandbox leaves a `.claude/.cc-writes` folder there; rmdir it); awk with a quoted program and `python3 -c` with quotes inside a compound call are refused: Write a .py file. See [[env-facts-for-planning]].
