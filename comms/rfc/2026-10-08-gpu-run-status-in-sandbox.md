title: tools/gpu-run --status must not report a live job as "killed" when called from the sandbox
author: lead
status: accepted
problem: `tools/gpu-run --status <id>` decides "running" with `kill -0 <pid>`. Only a bare call matches
  excludedCommands "tools/gpu-run *". Any chained or prefixed call (`;`, `&&`, `cd x;`, `tools/q`) runs inside the
  bubblewrap sandbox. Its PID namespace hides the host pid, so the call prints
  "not running and no exit code (killed or crashed)" for a job that is still alive.
  Evidence: lead PLAN c20261008-010844-c1. A chained call reported v5-smoke-20261008-010445 as killed. The bare
  call a minute later printed "running pid=2670899". I nearly planned a relaunch and a root-cause hunt on that
  false reading. A builder or referee that believes it could relaunch the job, which overwrites the results of a
  live run, or edit router/ or eval/ while the live job is reading them.
proposal: In tools/gpu-run:
  1. The wrapper also starts a heartbeat: `while :; do touch "$dir/heartbeat"; sleep 30; done &` and kills it
     before writing exit_code.
  2. status(): if kill -0 fails but heartbeat is under 90 s old, print
     "running (heartbeat <n>s ago; pid not visible here, the call is probably sandboxed)".
     Print "killed or crashed" only when the heartbeat is stale too.
  3. running_jobs() uses the same rule, so the slot check stays correct from a sandboxed call.
expected effect: Tiers are unchanged. Removes a false-failure path that can corrupt a measurement run (a relaunch
  overwrites runs/eval/<cand>/<suite>/ while the first job is still writing to it). Costs one touch per 30 s.
verify: Start `tools/gpu-run hb sleep 120`. A chained call `true; tools/gpu-run --status hb-<ts>` prints running.
  About 90 s after `kill <pid>`, it prints killed.
rollback: Revert the tools/gpu-run hunk.
decision: accepted by the human on 2026-10-08
