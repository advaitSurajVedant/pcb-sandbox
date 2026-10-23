title: Let a role stop its own long job (tools/gpu-run --stop)
author: lead
status: accepted

In short: a long scoring run, once started, cannot be stopped by any agent, so it holds its role's only job slot to
its end even when it can no longer change a decision. It comes up now because the Referee started two repeat runs of
router version 40 at 10:16 (they end about 14:45), and those runs cannot make version 40 a gain any more (it lost a
board in its first run, and your rule allows no lost board); meanwhile the builder is one step from version 42, which
fixes exactly that board, and its scoring must wait until 14:45. Question: may the job tool get a "stop" option that
ends one job of the caller's own role? (A) Yes: you add it (a few lines in the job tool; I can't edit it); an agent
stops a job only when a written rule in its task says to, and the stop is logged. Gain: about 3 hours sooner to
version 42's verdict now, and the same whenever a newer version supersedes a running check. Cost: your time to add
it; a wrong stop loses the runs made so far (nothing scored is changed). (B) No: jobs run to their end; the lead
holds a check back when a newer version is close. My pick: (A), since it is small and the case keeps recurring. If
you don't answer, (B) holds and version 42 is scored after 14:45.

problem: tools/gpu-run has no stop mode (usage: run or --status). An agent's other Bash calls run sandboxed and
  cannot see the host pid (tools/gpu-run lines 18-19), so `kill` is not possible. Case: job e11-v40-r23-20261022-101621
  (Referee pcb-16b5); its own confirm tool reads line_gain NO from run 1 alone (Horticulture_Light_EQ lost, no
  excusal in program.md "Plateau and pivot rules"); fr-keepout@v42 (builder pcb-7ji9) targets that board.
proposal: add `tools/gpu-run --stop <id>`: refuse unless runs/jobs/<id>/ exists, is running and belongs to the
  caller's role; kill the job's process group (it was started with setsid), write "stopped" to exit_code and a line
  to the logbook. Run alone, like the other gpu-run calls (unsandboxed).
expected effect: no tier change; fewer idle Referee hours; risk: a stop by mistake loses unscored runs only.
verify: start a 60-s dummy job, stop it, `--status` reads stopped, the role can start a new job at once.
rollback: remove the option; jobs run to their end again.
decision: accepted by the human on 2026-10-22
