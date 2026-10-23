---
name: noise-e11-v40
description: pcb-gpui part 1 CLOSED 10-22: e11 noise file for router champion v40 on dev-v2-rs2 via noise_e11.py (twin of noise_e7); floor .005, 0 flips; how to twin a noise tool for a new release
metadata:
  type: project
---
CLOSED 10-22 19:34 PDT (cycle 20261022-191853-c1); part 2 (noisy re-runs) held by the lead, not a task yet.
scoreboard/tools/noise_e11.py = private copy of noise_e6 (+e5) with names set; rows = v40's screen + confirm runs
(fr-keepout@v40-e11-r{1,2,3}, records runs/referee/pcb-16b5/record{,_r23}.json), read as A/A runs.
Result: 56 real (dev-v2-rs2 has NO synthetic boards), SE .001879, floor .005, clean 45/45/45, 0 flips, noisy 6
(Aleste 96% of the variance). Also closed pcb-cfpw "nothing registered" (fr-keepout.json read v41, not v44).

**Why:** a confirm run of the version that became champion is an A/A run of the champion (same command, release,
suite, seed, pinned CPUs), so no new job was needed for the noise file.
**How to apply:** next release's noise file = copy noise_e11.py, change the names; REWORD entries carry a
required flag (the "None in the N runs" / "STOP" lines exist only one at a time, the DRC-JSON line only when none is
kept). Set BESIDE [] and LOAD_WINDOWS {} unless a window was written down before reading; the e6 ones are 10-10 only.
eval/compare.py must equal the release commit (main() checks it); the e12 stage changed only metrics.py.
Related: [[rebar-v37]], [[noise-floor-files]], [[pin40-move]].
