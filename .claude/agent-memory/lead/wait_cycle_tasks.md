---
name: wait-cycle-tasks
description: Choosing builder and referee work in a cycle that only waits on a long job the driver cannot see (hidden test launched before the job-wait fix)
metadata:
  type: feedback
---

In a wait cycle, give the roles work that was already ordered behind the answer, not a new bead.

- Before naming a deferred bead as "the candidate" in STATUS or a handoff, open its notes in the same step. pcb-9fk was named twice (REVIEW and PLAN of 2026-10-10) though its note of 10-08 says superseded by pcb-c6x.
- A step gated on the answer only out of load caution (KiCad DRC, no routing) can run in the wait: rewrite the gate in the description, pin the script to the CPU group the job does not use (os.sched_setaffinity in the script; rg for it first, it may be absent), one process, and ask for uptime and /proc/pressure/cpu before and after in the bead note. Say in STATUS that "does not disturb the run" is a judgement.
- tools/cycle.py live_job() reads only runs/jobs/*/pid. A run with no folder there never makes the driver wait, whatever bd ready holds. That goes on the [human] line as their call (pause or short cycles). Never write a job record to steer the driver: tools and driver state are the human's.
- No work left: the PLAN is the job's newest note, the snoozes and the handoff (about 6 calls). Do not make up a task.
- A cycle can end right after its PLAN (kit update, "run ended" in git log): check git log for builder and referee commits before assuming the tasks ran. Not run = the same beads, no new spec (seen 2026-10-10 08:55).
- After a `human: tools/pcb updated` commit while a long job is live, read the diff's between-cycle actions (rg the function, e.g. torch_apply): their job guards use live_jobs() = runs/jobs/*/ and miss a run without a folder. A found gap = short RFC with options, no tool or state file touched; the driver's state (~/.local/state/pcb) is not read by me.
- A dashboard "accepted" on an RFC that offers options changes nothing unless the answer names one (tools/pcb:1830, INCOMPLETE). pcb-tq4 was accepted three times that way. Write RFCs so a bare accept applies: one proposal, with the alternative under "if you want otherwise, answer B"; for an RFC already open, ask for the letter on the [human] line.

**Why:** idle cycles cost a lead PLAN and REVIEW each (the weekly limit was hit on 2026-10-10 07:30), and a made-up bead costs a builder step too.
**How to apply:** first check of a wait PLAN, after the job's note. See [[planning-rules]] (wait cycles, wait PLAN bullets) and [[hidden-test-planning]].

## Index line as of 2026-10-11 11:55 (moved here whole to keep MEMORY.md small)
- [Wait-cycle tasks](wait_cycle_tasks.md) — open a deferred bead's notes before naming it a candidate; move DRC-only ordered work into the wait (pin CPUs, load notes); driver blind to a run = [human] line, no fake job record; cycle cut after its PLAN = same beads; kit update beside a live job: read its between-cycle actions; bare "accepted" on an options RFC changes nothing
