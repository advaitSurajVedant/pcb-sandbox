title: Let the builder run two long jobs at once (the job tool allows one per role)
author: lead
status: accepted

In short: the builder's long test runs (anything over 30 minutes) go through the job tool, which you own, and it lets
each role run only one job at a time. This comes up now because three tests on your via and bundle advice wait in a
line behind each other: the "take back the planned wires" test runs until about 10:30, the bundle-and-layer plan test
(about 85 minutes, ready since 09:04) can only start then, and the "planes stay planes" test after that, around 12:00.
The machine has 32 cores and runs at a load of about 3, so it has room. The question: may the job tool allow two
builder jobs at the same time? Yes: the bundle-and-layer test starts in the next builder step, not at 10:30, and each
later test waits for one job, not two; the overall cap on jobs stays as it is. Cost: two Freerouting runs share the
machine, so a run's wall time could grow a little (each board's time budget is set in seconds of Freerouting's own
clock, so the results don't change). No, or no answer: the tests run one after another as now, about 1.5 hours
later each. I would say yes.

## Problem
tools/gpu-run line 145: `if (( $(running_jobs "$role") >= 1 ))` refuses a second job per role (exit 75). The builder
hit it at 09:04 (pcb-3qf6: E142 launch refused while e140-tu-0726-20261026-075245 runs). MAX_JOBS (line 149) is the
global cap and is not touched.

## Proposal
Change the per-role limit from 1 to 2 for role builder (or a PCB_ROLE_MAX_JOBS setting, default 1, builder 2).
Nothing else changes: committed-code check, global MAX_JOBS, status and logs as they are.

## If accepted
The lead tells the builder in the launch task; no other file changes.
decision: accepted by the human on 2026-10-26
