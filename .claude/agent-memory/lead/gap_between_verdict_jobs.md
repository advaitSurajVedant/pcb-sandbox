---
name: gap-between-verdict-jobs
description: The PLAN that sees a verdict job's exit code can give that cycle's builder step a routing task, because the builder runs before the Referee launches the re-run job
metadata:
  type: feedback
---

A candidate's score is two jobs (first run, re-run of changed boards) and nothing may route beside either. The
PLAN that first sees job 1's exit code sits in a gap: in that cycle the builder's step ends before the Referee's
step launches job 2. Undefer the waiting routing bead for that one builder step instead of keeping the builder
idle until job 2 has ended.

**Why:** at PLAN c20261010-042904 the builder had idled about 100 min beside v21's first job, and my own handoff
said "deferred until the -rr job has ended", which would have added the whole re-run job to that. First used in
that cycle and CONFIRMED at its REVIEW: the builder's batches ran 04:35:12 to 04:45:45, the Referee launched at
04:49:13 (1-minute load .83; no file under runs/builder newer than the launch), and the bead closed in that one
step. The margin was 3.5 min on 11 min of routing, so the "fits one step" limit below is real.

**How to apply:**
- Only when the routing fits one builder step in the foreground (here about 21 min). Spec: no gpu-run job, nothing
  in the background, last batch end time and `uptime` in the bd note; the bead keeps its absolute routing gate as
  first call, so an unfinished bead waits behind job 2.
- Referee spec: bare `tools/gpu-run --status` and `uptime` right before the launch; uptime's 5- and 15-minute
  values carry the builder's batches, so the 1-minute value and the pressure counter are the witnesses.
- Checked in code that day: eval/jobs/aa_runs.py restores router/ from the plan's pinned commit into its own
  worktree, so a builder commit under router/ does not block the launch; tools/gpu-run needs router/ and eval/
  equal to HEAD (true once the driver has committed the builder's step); tools/cycle.py waits on a job when no
  builder or referee bead is READY (in_progress beads do not end the wait; logbook line "job-wait <id> <min>").
- The PLAN that sees the LAST job's exit code (re-run ended, verdict step next) is a free builder window too: the
  Referee's verdict step computes from stored rows. But then the builder routes between the job's end and the
  Referee's "end of job" load reading: take `uptime` and /proc/pressure/cpu yourself in that PLAN's first call
  and write them into the scoring bead as the job's end reading (PLAN c20261010-052548: .056 s per min). The gate
  in the builder's bead names jobs by time stamp, not by name, so a later hidden-test job closes it.
- Related: [[planning-rules]] (a candidate's score = 3 referee steps, 2 jobs: order other routing in the same PLAN).
