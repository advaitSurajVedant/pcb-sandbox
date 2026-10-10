---
name: review-noise-floor-step
description: REVIEW of a noise-floor (A/A) step - the per-board load columns of the noise file, plus uptime and load.tsv at the REVIEW's end, found two load windows no handoff named
metadata:
  type: feedback
---

In a REVIEW of a noise-floor step, sort the per-board load values by start time before accepting the report's
"no run is dropped for load"; and take one `uptime` plus `tail -4 runs/state/load.tsv` before writing STATUS, even
when no handoff mentions load.

**Why:** 2026-10-10 (e6 floors, pcb-npg step 2): the report used the 5-minute load at each run's start and end
(1.43, 1.54) while aa2 had 20 boards started at a 1-minute load above 6, up to 62 (11:45 to 12:05, no cycle step
running). I saw it only because the builder's table over the same runs had a load column (P8000 62.27). The same
REVIEW's last uptime (15-minute value 9.21) showed a second window beside the live gate 1 job that both steps of
the cycle had run through unnoticed (load.tsv: load1 42 at 16:12:34, all 32 CPUs about 20 points busier).

**How to apply:**
- Noise file: `jq -r '.boards | to_entries | map({s: .value.started_by_run[1], l0: .value.load1_start_by_run[1],
  l1: .value.load1_end_by_run[1]}) | sort_by(.s) | map(select(.l0 > 3 or .l1 > 3)) | .[] | [.s, .l0, .l1] | @tsv'
  scoreboard/noise/<release>-<suite>.json` (`>` passes, `>=` is refused; `end` is a jq keyword).
- Pair SEs without a jq variable: per board `(.[0]-.[1])*(.[0]-.[1])/2`, then `add * 2 | sqrt` over `length`;
  the 3-run sample variance is the sum of the 3 squared pair differences / 6. Recompute of the floor: one jq -s
  over the 3 results.jsonl with group_by(.board).
- load.tsv columns: time, load1, load5, load15, running/total, cpu_busy_%, iowait, mem_avail_GB, per-CPU busy %
  (each % is the average since the line before; lines about 10 min apart).
- rg skips runs/ (git-ignored): `--no-ignore`. cpu.json is pretty-printed (rg -o on one line finds nothing);
  `find -exec` is refused; read per-board values from the noise file or the builder's table instead.
- A stored run touched by a step: `find <runs> -newermt '<cycle start>'` without -type lists new folders too (an
  empty .claude/.cc-writes appeared in a stored s0 during a builder step that only read it).
- The floor is the Referee's: a bd note on its bead ("first item of the next step"), a Risks line and the [human]
  line; no number changed by me; a rule for dropping a run for load would be an RFC (program.md and
  eval/PROTOCOL.md had none on 2026-10-10).
- Budget: this REVIEW used about $3 of $4. Find everything first, then write ledger and STATUS once; a late
  finding costs a second round of edits. See [[load-beside-a-verdict-job]] and [[review-two-measurement-steps]].
