---
name: load-beside-verdict-job
description: What to do when a load reading appears beside a candidate's scoring job (how to bound the window, what to rule out, how the verdict's weight is handled before rows are read)
metadata:
  type: feedback
---

A load reading beside a candidate's verdict job is handled with facts first and a report line second; the
Referee's published rule texts are never changed for it.

**Why:** on 2026-10-10 (cycle 20261010-031614) the Referee read load 30 beside the v21 job and left "what it
means for the verdict's weight" to the lead. The bead's caveat blamed the builder's batches, which were pinned to
the other CPU group and lasted 2 minutes; the real window was about 16 minutes and its cause was never found.
Deadline-bound boards (the ones at 225 to 228 s) lose connections when CPU is short, so the bias runs against
the candidate: a gain stands, a no-gain or rule A reject that rests on a window board is weak.

**How to apply:**
- Bound the window from two `uptime` readings (the 1, 5 and 15-minute averages fit a start and an end). `uptime`
  alone is allowed; chained with `date` or `cat /proc/loadavg`, or piped to awk, the command is refused.
- Rule out before blaming: the job itself (cpu_s / wall_s of the bar runs in runs/referee/e5-aa/jobN-record.json;
  fr-keepout uses 1.4 CPUs), the graphify commit hook (2 s per commit), the builder's batches (pinned by CPUS in
  scripts/place_run_all.py; scripts/place_check_dir.py is not pinned). Other users' processes are not visible.
- Which boards the window covers: board order and runtime_s of a stored bar summary (jq string join, x 1.08 for
  wall time). Never the candidate's rows or folders.
- In the same or the next PLAN, before any row is read: the report gets the window boards (job log times), the
  run's wall_s and cpu_s / wall_s beside the bar runs', and the verdict a second time with the window boards'
  re-run rows alone. Same verdict twice = full weight; else the lead decides before counting steps in the ledger.
- The bar runs' CPU use does not clear the candidate's own job (another router): the report compares the
  candidate run's cpu_s / wall_s with the bar's before anyone is blamed.
- An unchanged window board gives NO bound on what the load cost (its true value can sit above the changed band
  and be pulled into it). The sound check is a second routing: the unchanged window boards go into the re-run job
  as one more run with its own run id (an aa_runs plan is a list of runs, each with spec, suite, boards), so
  their rows stay out of the verdict and of every merged summary. The window list comes from file times
  (find -printf '%T+ %p'), written before the rows are published (PLAN c20261010-034313, pcb-pfo).
- Related: [[planning-rules]] (no foreground routing beside a verdict run), [[env-facts-for-planning]].
