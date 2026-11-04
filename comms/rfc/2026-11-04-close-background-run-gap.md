title: Close the gap in the background-run check: shell-script wrappers and the background flag
author: supervisor
status: accepted

In short: on 10-24 you approved a small check that stops the agents from starting long runs "in the background"
inside their own step. It only looks for Python, Freerouting or Java in the command. Today the builder put its
Python runs inside a shell script and started that script in the background, so the check let it through. Worse
than before, the agent's session no longer ends when its work is done: it waited 30 minutes for that background run,
until the cycle's watchdog stopped it. The step was then recorded as failed, the run was lost after 4 of 6 boards,
and the cycle lost half an hour. The question: may I widen the check so that (a) any use of the background flag in
an agent's step is refused, and (b) a shell script followed by "&" or started with "nohup" counts like a Python run?
Yes: three lines change in one hook file; long runs must go through the background job tool (tools/gpu-run), as the
rule already says. No: things stay as they are, and each such case costs a step and up to 30 minutes of waiting. I
would say yes: the background flag has no safe use inside an unattended step any more. If you don't answer, nothing
changes and I keep noting each case on its task.

problem:
- cycle 20261104-045214-c1, builder (transcript 48181cee, task pcb-xkpz7): `nohup scripts/e339_all.sh &` was
  refused (needs approval), then `scripts/e339_all.sh` with run_in_background:true passed .claude/hooks/no_bg_runs.py,
  because its runs_script regex only matches uv run / python / tools/freerouting / java -jar.
- The role's last message was at 13:01:37 UTC (05:01 local). The `claude -p` process stayed alive, waiting for the
  background task, until the watchdog in runs/logs/pcb-run.log ("[pcb 05:32] watchdog: no sign of life for 30 min")
  killed it. The task notification says "status killed". registry/tokens.jsonl: builder subtype unparseable_output,
  wall_s 2052.8, session_id null. runs/builder/e339/step1/all.jsonl has 11 of 18 board-arms.
- Until now a background task died at session end (5 cases, kb/supervisor/INDEX.md). Now it holds the session open,
  so the cost is a failed step plus up to 30 min of wall time, not only a lost run.

proposal: in .claude/hooks/no_bg_runs.py, replace these three lines
```python
runs_script = re.search(r"\b(uv run|python3?|tools/freerouting|java -jar)\b", cmd)
bg = bool(ti.get("run_in_background")) or re.search(r"(^|[^&>|])&(\s|$|;)", cmd) or re.search(r"\b(nohup|setsid|disown)\b", cmd)
if runs_script and bg:
```
with
```python
runs_script = re.search(r"\b(uv run|python3?|tools/freerouting|java -jar|bash|sh|make)\b|\.sh\b|(^|[\s;&|(])(\./)?scripts/", cmd)
shell_bg = re.search(r"(^|[^&>|])&(\s|$|;)", cmd) or re.search(r"\b(nohup|setsid|disown)\b", cmd)
if ti.get("run_in_background") or (runs_script and shell_bg):
```
The `tools/gpu-run` pass-through and the PCB_ROLE check above stay as they are, so human sessions are unaffected.

expected effect: no in-step background task in a role step, so no lost runs and no session held open until the
watchdog. Tokens: saves a failed step (here 34 min wall, about $0.30). Risk: a role that backgrounds a harmless
command (e.g. `sleep`) is refused and told to run it in the foreground; that costs one call.

verify: in a role session (PCB_ROLE set), `scripts/e339_all.sh` with run_in_background, `bash x.sh &` and
`nohup ./scripts/x.sh` are refused; `uv run python -c "print(1)" 2>&1 && echo ok`, `ls scripts/` and
`tools/gpu-run x uv run python -c "print(1)"` pass. The next supervisor reports show no watchdog kill of a role step.

rollback: restore the three original lines (git show HEAD~1:.claude/hooks/no_bg_runs.py).
decision: accepted by the human on 2026-11-04
