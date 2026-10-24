[E066 step 2 of 5] Shift whole bundles to close the reachable opens on 4 stored boards

Goal: build the shift-the-whole-bundle move and find out, on Router v40's STORED end boards (no Freerouting run), whether
it closes ALL open connections legally within the time left on Horticulture or ExG (large boards), or on both pwm-2420
and nunchuk (medium). This is E066's one step on its blocker: if it misses, the lead stops E066.

Read first, only these: `python3 tools/lab.py exp show E066`; comms/handoffs/builder/2026-10-24-pcb-fyj3.md;
runs/builder/e066/all2.out; router/bundle_finish/blocked.py. Do NOT re-read router/fr_keepout/ or older finisher
handoffs (step 1 spent 25 calls there). Their result is known: grid A*, single-wire rip-up and bundle rip-up closed 0
opens on nunchuk, poncho, pwm, ExG.

Correction to step 1's time table: the harness kills a board at the suite's wall budget (budget.wall_s_per_board in
eval/suites/rs/dev-v2-rs2/dev-v2-rs2.json: 600 s), not at v40's internal 560 s. Time left = 600 - v40 runtime - 10 s margin.
From runs/builder/e066/part0_raw.json: Horticulture ~336-364 s, pwm ~294-304 s, nunchuk ~114 s, ExG ~31-42 s.
The boards with 40+ opens (Aleste, Karabas, 120-channel, PSLab) have under 20 s: out of scope.

Work (run 1 of each board first):
1. Horticulture (1 open, "walled by pads" on your grid): the designer routed it, so check the wall at half your grid
   pitch and on both layers with a via before giving up. One line in the out file.
2. Build router/bundle_finish/shift.py: for an open blocked by a bundle, move every wire of that bundle together
   sideways by the clearance needed (keep their spacing, move their vias with them), then lay the open connection in
   the freed lane. For "free" opens, lay with the exact rules (clearances from the board's .kicad_dru and netclasses,
   the wide widths), not the loose grid. Keep a move only if DRC (tools/kicad-cli pcb drc) shows no new short or
   error and no other connection opens.
3. Run on Horticulture, ExG, pwm, nunchuk, each with its time left as a hard timeout, in the foreground through
   tools/q. No background Bash and no sleep/poll loops. If one board needs over 5 min of wall, stop it and report
   that as the blocker.
4. Write every try to runs/builder/e066/moves.jsonl (board, open, bundle moved, kept or not, why). It is the data a
   later learning bet would use.
5. A board that closes all its opens in run 1: run its runs 2 and 3 too.
6. No-op test: on one board v40 leaves clean, the finisher exits in under 1 s and the file is byte-identical.

Done when: the handoff has a table per board (opens before/after, seconds, DRC errors before/after, moves tried/kept)
and the gate's answer, informational: all opens closed legally within the time left, in all 3 runs, on Horticulture or
ExG, or on both pwm and nunchuk. Met: the next step wires it after v40 and registers. Missed: name the blocker in
numbers (no legal shift / DRC error added / time). Do not register a version this step.

Budget: 1 builder step, at most 45 tool calls. Print at most 20 lines per command; details go to files.
