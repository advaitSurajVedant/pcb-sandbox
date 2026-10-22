# Builder handoff: pcb-qehh PART 1, step 16 (cycle 20261021-194606-c1)
Status: IN PROGRESS (task stays open). Builder numbers, informational.

## Done
- Stored-file half: runs/builder/pcb-qehh-notes.md (also in bd notes).
  - .kicad_dru e9 -> e10 differs only on nunchuk (0.4 mm on Net-(L1-Pad1), Net-(R11-Pad1)) and
    poncho (0.8 mm on Net-(R14-Pad2)). wavegen and rtc: identical inputs.
  - Freerouting unrouted e9 -> e10: nunchuk 0 -> 5, poncho 0 -> 3 (points to widths);
    wavegen 3 -> 2 on the same input (Freerouting not inert there); rtc 2 -> 2.
  - Settings line: freerouting_cap_s 254.9 -> 509.9, job_timeout_s 203 -> 407 (scaled with budget).
- Not done: nearest-other-net-copper check per open net.
- Scripts: scripts/qehh_diff.sh (stored diff), scripts/qehh_part1.py (2x2 harness, untested).

## Not done: the 2x2 routing
Skipped because job ldt0-step8-20261021-194138 still held CPUs 0-7,16-23 (running at 19:50).

## Next step
1. tools/gpu-run --status ldt0-step8-20261021-194138 must show it ended (do not read its rows).
2. Foreground, each call under 8 min: python3 scripts/qehh_part1.py 600, then python3 scripts/qehh_part1.py 300
   (each 8 routes, --jobs 4); then python3 scripts/qehh_part1.py --table.
3. Check the e10/600 cell reproduces the bar's opens (rtc 1, nunchuk 2, poncho 2, wavegen 1) and e9/300 is clean.
   If not, the harness differs from the suite: stop and say so.
4. Write runs/builder/pcb-qehh/part1.md (16-cell table, budget-or-widths answer in one sentence), then PART 2.
Note: the pyright "eval import" warning in qehh_part1.py is harmless (sys.path set at run time).
