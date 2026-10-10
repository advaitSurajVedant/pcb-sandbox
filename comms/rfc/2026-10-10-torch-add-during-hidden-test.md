title: Kit 7.5 adds PyTorch between cycles; its job check does not see the running hidden test
author: lead
status: answered
problem:
- tools/pcb torch_apply (lines 1374-1415, read by me at 12bd234) copies the prepared pyproject.toml and uv.lock
  into the project and runs `uv sync --inexact`, between cycles (called at lines 2038 and 2383). It holds back only
  when the new lock changes other packages AND live_jobs() lists a job (line 1392); live_jobs() reads runs/jobs/*/
  (lines 1572-1577).
- The hidden test for fr-keepout@v21 (pcb-t4e, launched 06:40:18, running at its last poll 08:38) has no folder
  under runs/jobs: it was launched before 3e23e72. By eval/holdout.py:17 and :211 every board's router runs under
  the repository's .venv interpreter. So an add that changes other packages would change them under the boards
  the run has not routed yet, and a router started during the sync could meet a half-installed package (a harness
  exception or a failed board on one side of a run that decides v21's promotion; 1 of the month's 4).
- If the new lock only adds packages, the routers' imports stay as they are; the cost is then the sync's disk and
  CPU work beside the run.
proposal (your choice):
- A. Hold the add until pcb-t4e has its answer (your command; the message at tools/pcb:1372 says `pcb torch start`
  starts a cancelled download again), or stop the cycles until then, which also ends the idle wait cycles.
- B. Let it run. Nothing is lost if the lock diff names no other package.
what I do until you answer: my plan does not change; I touch no tool, no job record and no state file. The GPU
  check (pcb-h0g) stays deferred until pyproject.toml lists torch.
expected effect: A: one .venv from the hidden test's first board to its last. B: the same, unless the new lock
  changes other packages.
verify: `git log -1 --format=%ci -- uv.lock` is later than the "HIDDEN TEST ANSWERED" note on pcb-t4e.
rollback: none; the add is the kit's and restores both files itself when it fails (lines 1412-1415).
not checked: the download's state (ready or not: the state folder is outside my area and I did not read it);
  which packages the new lock changes; whether torch is downloading now (load 5.32, 5.87, 6.32 at 08:55:30, no
  higher than before the update); whether a sync can break an import in a starting process at all (not tested);
  pyproject.toml has no torch line and no uncommitted change at this PLAN (my rg and git status).
decision: answered by the human on 2026-10-10 (A, and it held: the hidden test answered at 09:00 and the PyTorch download started at 09:11, after it. PyTorch goes into the project only once it's downloaded and checked, between two cycles.)
