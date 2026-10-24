# E069 step 1 of 3: fast (windowed) bundle finisher on the large boards (`python3 tools/lab.py exp show E069`)

Why: 7 of the 10 boards still unclean after the bundle finisher (bundle-finish-v1, E066) are large. The finisher builds
its fine grid over the whole board, so on OpenHardwareExG one try took 48 s with about 35 s left (comms/handoffs/builder/
2026-10-24-pcb-qp3g.md). It has never acted on a large board in time.

Inputs: router/bundle_finish/{blocked,lay,shift,finish}.py, scripts/e066_run.py (run with /usr/bin/python3); v40's stored
end boards: runs/eval/fr-keepout@v40-e11-r{1,2,3}/dev-v2-rs2 (board files + rows with runtime_s and opens). Time left =
600 s (budget.wall_s_per_board in eval/suites/rs/dev-v2-rs2/dev-v2-rs2.json) - the row's runtime_s - 10 s margin.

PART 1 (table first, cheap, no build): for each large board not clean in all 3 v40 runs, per run: time left, router's own
end opens and the scorer's unconnected count. If no large board has 20 s or more left in all 3 runs, stop here: write the
table in the handoff and say "stop E069" (no build).

PART 2: behind a new switch, off by default (e.g. `window=True` on the finisher entry), build the grid only in a window per
open: the open's bounding box plus a margin (start 3 mm; grow once to 8 mm if no path), with the blocking bundles inside
it; same shift, DRC and keep rules as v1 (keep a move only if no counted violation type rises and opens drop). Hard stop at
the board's time left. Switch off = byte-identical to v1 (test it on one board, as e066_noop.py does).

PART 3: run it in the foreground (tools/q, no background Bash, no sleep loops) on every large board from PART 1 with 20 s
or more left, all 3 runs, each with its time left as a hard timeout; plus Horticulture run 3 once (a check that the window
does not lose v1's medium-board result). Over 5 min of wall on one board: stop it and report.

Done when: the switch and its no-op test are in, and the handoff gives the table (board, run, time left, opens before ->
after, seconds, DRC types before/after) and the gate, informational: every open closed legally within the time left in
all 3 runs on at least 1 large board. Do not register a version this step. Budget: this one builder step.
