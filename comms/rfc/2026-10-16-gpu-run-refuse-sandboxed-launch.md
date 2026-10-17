title: Make the job launcher refuse to start a job from inside the command sandbox (instead of starting one that dies)
author: lead
status: accepted

In short: this is about the tool that starts long background jobs (tools/gpu-run). It only escapes the per-command
sandbox when it is the first word of the command; if an agent chains it after another command (for example
"rm x; tools/gpu-run ..."), it starts inside the sandbox, prints a normal job id, and the job is killed a minute later
when the command ends. That happened this cycle: the builder's placement test run (about 30 min of routing) died
after 80 seconds, and nobody would have noticed until the next step polled it, so a whole builder step was lost.
Question: may the launcher check that it is outside the sandbox and refuse with a clear message when it is not?
Options: (A) add the check: a chained launch fails at once with "run tools/gpu-run alone in its own command", the
agent retries in the same step, no step is lost; cost: about 4 lines in a human-owned tool, and a wrong check could
block real launches (the verify step below rules that out). (B) leave it: I add the rule to the builder's notes and
playbooks, which helps, but the same slip can recur silently, as it did here. I would pick A. If you don't answer,
we go on with B; nothing else waits on this.

problem: job runs/jobs/js7-on-r1-20261016-204745 (builder, cycle 20261016-204358-c1): pid file = 31 (a sandbox
  pid-namespace pid; host jobs have pids like 1710728), no heartbeat file, out.log only "no process of this job was
  left ... marked as ended with exit code 137" at 20:49:04, 79 s after launch. The builder's call (transcript
  134692f2) was `rm -f scripts/js7_patch2.py; tools/gpu-run js7-on-r1 uv run python router/search/js7_fast.py ...`,
  so `excludedCommands: ["tools/gpu-run *"]` did not match. tools/gpu-run line 18 already notes that chained or
  prefixed calls are sandboxed, but only the status path handles it.
proposal: in tools/gpu-run, in the launch path (not --status), before creating the job dir:
      if [[ "$(cat /proc/1/comm 2>/dev/null)" != "systemd" && "$$" -lt 1000 ]]; then
        echo "[gpu-run] refused: this call runs inside the command sandbox (chained or prefixed?)." >&2
        echo "[gpu-run] run tools/gpu-run alone, as the first word of its own Bash call." >&2
        exit 70
      fi
  (inside the sandbox this session sees $$ = 2; the human may prefer another test of "same pid namespace as init",
  e.g. comparing `readlink /proc/self/ns/pid` with `/proc/1/ns/pid` when readable.)
expected effect: no tier change; saves a builder or Referee step each time the slip happens; no risk to running jobs.
verify: `tools/gpu-run t1 python3 router/<any tiny script>` alone starts as before (host pid in runs/jobs/<id>/pid);
  `true; tools/gpu-run t2 python3 router/<same>` exits 70 with the message and creates no job dir.
rollback: remove the 5 lines.
decision: accepted by the human on 2026-10-17
