---
name: place-v2-grid-runs
description: place-v2's 3 grid runs for its floor and bar (pcb-t27j) — recorder, run ids, the wave command, run 1's numbers and minutes, the load rule, and the traps (tiers.flags is not the cap flag, load.tsv cadence, stdout to a file)
metadata:
  type: project
---

place-v2's floor and grid bar need 3 grid-packing runs, one per step (pcb-t27j, opened 2026-10-12). Follows
[[place-v2-step1]]; the publish step afterwards is the lead's to order (copy [[place-v1-p1-run]]'s noise + bar tools).

**State after step 1 (2026-10-12 01:17):** run 1 `grid-place-v2-e7-aa1` DONE: 35 rows, mean T2 .598157, clean 3 of 35,
P0 fails 10 (no grid fit; a result), T0 fails 10, 3 boards with shorts, 5 boards with a DRC type at the report cap,
no censored row, no LOADED wave; 39.0 min first pre to last post, each 4-board wave 4.3 to 4.5 min (one board per
wave runs to about 260 s). Report scoreboard/reports/2026-10-12-place-v2-grid-run1.json and .md. Runs 2 and 3
take one step each. Run 2 `...-aa2` has ONE wave (4 rows) and it is LOADED, so by the lead's rule aa2 cannot enter
the floor or the bar: the lead decides between finishing it as informational plus a 4th run, or a new id
(`...-aa2b`, my pick). Read the PLAN and the bead's last notes before any wave; start neither on my own.

**State after step 2 (2026-10-12 02:24):** the lead answered (b): aa2 stays at 4 rows (informational, in no floor
and no bar) and run 2 = `grid-place-v2-e7-aa2b`, DONE: 35 rows, mean T2 .597604, clean 2 of 35, the same 10 no-fit
boards and the same 5 cap boards as run 1, no LOADED or marked wave (loads under 3.2), 38.2 min. Report
scoreboard/reports/2026-10-12-place-v2-grid-run2.json and .md; it names aa2 as set aside (tool: ASIDE, set_aside,
with_aside, used for N >= 2 so run 1's report still equals its rebuild). Runs 1 and 2 side by side
(runs/referee/place-v2-grid/diff_runs.py N M): T2 differs on 11 of 25 routed boards, largest .0321, 1 clean flip
(bypass_crossmix). LEFT: run 3 = `grid-place-v2-e7-aa3` (step 3), which closes the bead with the ids aa1, aa2b, aa3.
The lead's stop rules for runs 2 and 3: a LOADED wave stops the run at that wave (report "not entered", next id
aa2c / aa3b); 3 recorder refusals (exit 3) in a row end the step; no sleep loops. A new run id must be added to
rec.py's RUNS and to plan.json's runs (check compares them), and a set-aside run to the report tool's ASIDE.

**State after step 3 (2026-10-12 03:41):** run 3 is NOT done. `grid-place-v2-e7-aa3` was stopped at wave 2 by the
lead's rule 1 (load.tsv sample 23.59 at 03:33:53 inside the wave; 8 rows, informational, in no floor and no bar).
Report scoreboard/reports/2026-10-12-place-v2-grid-run3-not-entered.json and .md (tool mode
`place_v2_grid_run.py RUN N --stopped`, the run must be in NEXT_ID). Prepared: rec.py RUNS and plan.json end with
`grid-place-v2-e7-aa3b` (check ok), ASIDE names aa3 from report 3 on (ASIDE_FROM), so the next step is step 4 =
aa3b's 9 waves, `place_v2_grid_run.py grid-place-v2-e7-aa3b 3`, close with aa1, aa2b, aa3b. Read the bead's last
note and the PLAN first: I asked the lead whether to fix (a) a between-waves hold or (b) a run composed from
not-LOADED waves before aa3b's data. Bursts that night: 03:21:49 (23.05) and 03:33:53 (23.59), 12 min apart, half
the height of the 2-hourly ones (43 to 52); a wait rule I wrote on the bead before the readings avoided the first
and not the second. A pre-wait is my own choice, not the lead's spec: write its rule on the bead BEFORE the
readings, with a latest start time, and say it in the note. place_suite writes summary.json after every wave
(n = rows so far): unfinished = n != 35, not a missing file.

**The slip to avoid:** I started aa2's wave 1 although `pre` printed a 1-minute load of 45.69 (all 32 CPUs busy),
because the recorder only marked waves above 6. A reading before a wave that is above the LOADED limit spoils the
run before it starts. rec.py `pre` now exits 3 there (4th word `go` overrides): on exit 3 wait and read again in a
later call, never `go` for a floor run. A burst near load 46 on all CPUs met a wave in two cycles running, each
about 40 min into the Referee's step; its source is not visible from the sandbox.

**Why:** place-v2 decides promotion of placement and search versions since its release; no version gets a verdict
on it before the floor and the bar exist.

**How to apply (next step, about 12 calls):**
1. Write `runs/referee/place-v2-grid/step.json` = `{"step": N, "item0": "<date of the first call>"}`.
2. `uv run python runs/referee/place-v2-grid/rec.py check RUN` (guards + the wave lists; plan.json must read the same).
3. One wave per Bash call, foreground, timeout 600000 (wave boards = the line `check` printed):
   `uv run python runs/referee/place-v2-grid/rec.py pre RUN N && uv run python -m eval.place_suite RUN --source grid
   --jobs 4 --cpus 0-7,16-23 --manifest eval/suites/place-v2.json --boards A,B,C,D > runs/referee/place-v2-grid/<tag>.out
   2>&1 && uv run python runs/referee/place-v2-grid/rec.py post RUN N`; after wave 9, in the same call, the
   place_suite command with no --boards and `rec.py post RUN summary` (must show scored_now 0, rows 35).
4. `uv run python scoreboard/tools/place_v2_grid_run.py RUN N` (report; refuses an unfinished run; `--check` after).
5. bd note: run id, mean T2, clean, wall minutes, LOADED waves, what is left. The last step closes the bead.

Lessons:
- `uv run python -c "..."` inside a compound call is refused ("requires approval"): put every check in a file.
- A `bd update --append-notes ... &&` in front of the wave chain makes the whole call refused: the bead note goes in
  its own call, the wave call is exactly pre && place_suite > file 2>&1 && post.
- A whole run step took 25 calls and 41 min (02:24 from a 01:43 start): the report, note and handoff fit after it.
- place_suite's stdout prints the wave's mean T2: send it to a file, so no tier is read before the run ended.
- `tiers.flags` = the FAILED TIERS of the row (P0, T0, T1...), not a DRC cap flag; the cap is
  `tiers.detail.capped_types`. My first report named 32 "cap" rows from the wrong field; the true count was 5.
- LOADED limit is 21.4, not 20: place-v1's stored grid runs have a largest post reading of 16.4 (> 15), plus 5
  (the lead's rule). runs/state/load.tsv has one line every 11 min, so most waves hold no sample; a sample that
  falls between a post and the next pre is filed by the report tool under the wave before it.
- A run split over two steps: wall = `wave_min_sum`, not first pre to last post.
- 10 of 35 boards have no grid fit on place-v2 (8 of 34 on place-v1): the grid bar will be low; say the count
  beside any mean T2 of the grid.
