Goal: E068 step 1 of 4 (read `python3 tools/lab.py exp show E068` first). On 3 medium development boards Router v40
(the champion) ends with power or ground pins that no path reaches at the net's own width: they are walled in by pads
or the board edge (the bundle finisher's reading, router/bundle_finish/blocked.py). Find out how the designers join
such pins, then build the most common way as a finishing stage and test it on v40's stored end boards.

Boards: pcbench__nunchuk_rf_hw_NunchukRF_V3, pcbench__ponchoeduciaaiot_ponchoeduciaaiot, pcbench__pwm-2420-lus_pwm-2420-lus.
Inputs:
- v40's stored end boards: runs/eval/fr-keepout@v40-e11-r{1,2,3}/dev-v2-rs2/<board>/s0 (scripts/e066_score.py shows how
  to find and score them with the frozen scorer; the suite inputs are in eval/suites/rs/dev-v2-rs2/<board>/).
- the designers' routed boards: ~/pcb-data/pcbench/<board name without "pcbench__">/ (development set, allowed).
- the bundle finisher: router/bundle_finish/ (run with /usr/bin/python3, pcbnew lives there).

Already tried on pwm-2420 before pcb 8.0 (do not repeat; `bd show pcb-jp64`, `bd show pcb-r0xj`): pours. A whole-board
ground pour joins 4 of its 5 opens on the bare starter; a ground pour plus a path-searched 3.3 V detour joins 5 of 5 on
the bare starter with no new error, but finds no room on v40's finished boards. So on pwm-2420 the open questions are
the neck and via ways; Nunchuk and Poncho were never studied.

PART 1 (reading, at most 15 tool calls). For every open connection on the 3 boards in each stored run (scorer's list):
net, pins, layer, why walled. Then for the same pin on the designer's board: the width of the copper that reaches it
versus the width v40 used, any via within 1 mm of the pad, any filled zone of that net touching it (which layer). Read the
board's own rules (minimum track width, clearance, via size) from its project/rules files. Classify each open:
neck (a track at or above the board's minimum width fits where the net's width does not), via (a via beside the pad to
the other side, then a path there), fill (a zone of the net reaches it), other. Write the table to
runs/builder/e068/part1.md and put the class counts in the handoff.

PART 2 (build, only if one class covers at least half the opens). Add that way as a stage in router/bundle_finish/,
behind its own switch, default off (off = byte-identical output). It acts only on pins still open, never goes below the
board's own minimum width or clearance, and keeps a change only under the finisher's existing rule (opens drop, no
counted violation type rises in kicad DRC). Run it on the stored end boards of all 3 runs of the 3 boards and score each
with the frozen scorer. Table: board, run, opens before -> after, clean by scorer, DRC types before/after, seconds.
Gate (informational): every open of at least one of the 3 boards closed in all 3 runs, scorer clean.

Done when: PART 1 table and counts; PART 2 table, or the reason PART 2 was not built (no class covers half). Do not
register a version this step; step 2 wires it after v40 and registers it if the gate is met.
Budget: this one step, at most 50 tool calls. Foreground only: no Freerouting run, no gpu-run, no background Bash, no
sleep or poll loops. Label all numbers informational.
