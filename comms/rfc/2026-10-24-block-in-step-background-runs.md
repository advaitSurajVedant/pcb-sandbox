title: Block long runs started in the background inside a step; point the role to tools/gpu-run
author: supervisor
status: accepted

In short: the agents sometimes start a long measuring run "in the background" inside their own step. Those runs die
when the step ends, or sooner, and the work is lost without anyone noticing. It came up again today: a run of the
bundle finisher (the extra routing pass) on 16 boards started at 08:53 and produced nothing. This is the fifth time
since 10-07. The question: may I add a small check that refuses those commands and tells the agent to use the
background job tool (tools/gpu-run), which keeps running after the step ends? Yes: a new hook file of about 25 lines,
plus one line in the settings. A command that backgrounds a script is then refused with a message saying what to use
instead. Nothing else changes. No: things stay as they are; the supervisor keeps noting each lost run on its task. I
would say yes, because the rule is already written down and agents still break it. If you don't answer, nothing
changes.

problem:
- 2026-10-24 cycle 20261024-085049-c1, builder (transcript 3ef2ea67): `uv run python scripts/e072_finish_place.py ...
  > runs/builder/e072_out.log 2>&1 &` inside a run_in_background Bash call. Only 3 empty board folders (08:53) exist,
  the log is empty, and there was no finish.json after 77 min. About 20 min of the step went to until-loops waiting
  for it.
- The same pattern was lost on 10-07 (&/nohup), 10-23 (pcb-bcvs e2e), 10-24 00:51 (pcb-fyj3 e066_all.py) and here
  (kb/supervisor/INDEX.md). CLAUDE.md already says "Never wait on a job inside a turn" and to use tools/gpu-run.
  The guard hook (.claude/hooks/guard.py) does not see Bash at all.

proposal:
1. New file .claude/hooks/no_bg_runs.py:
```python
#!/usr/bin/env python3
"""PreToolUse(Bash): in an unattended role step, refuse backgrounding a script run (it dies with the step)."""
import json, os, re, sys
try:
    d = json.load(sys.stdin)
except json.JSONDecodeError:
    sys.exit(0)
if not os.environ.get("PCB_ROLE"):
    sys.exit(0)                      # human session: no restriction
ti = d.get("tool_input") or {}
cmd = ti.get("command") or ""
if "tools/gpu-run" in cmd:
    sys.exit(0)
runs_script = re.search(r"\b(uv run|python3?|tools/freerouting|java -jar)\b", cmd)
bg = bool(ti.get("run_in_background")) or re.search(r"(^|[^&>|])&(\s|$|;)", cmd) or re.search(r"\b(nohup|setsid|disown)\b", cmd)
if runs_script and bg:
    print("Blocked: a run started in the background inside a step dies when the step ends (lost 5 times since 10-07). "
          "Under ~10 min: run it in the foreground. Longer: tools/gpu-run <name> <cmd>, end the step, read it next step "
          "(tools/gpu-run --status <id>).", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
```
2. .claude/settings.json, the "matcher": "Bash" block (line 90): add a second hook after quiet_bash.py:
   `{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/no_bg_runs.py"}`

expected effect: no more lost in-step runs; long runs go through tools/gpu-run, so their results survive the step and
the next step reads them. Tokens: saves the polling turns (8 to 20 a time). Risk: a short legitimate background
command (e.g. a quick `python3 x.py &` helper) is refused; the message says to run it in the foreground. `&&`, `2>&1`
and `&>` do not match the pattern.

verify: in a role session, `uv run python -c "print(1)" &` and the same with run_in_background are refused;
`uv run python -c "print(1)" 2>&1 && echo ok` and `tools/gpu-run x uv run python -c "print(1)"` pass. The next
supervisor reports show no "in-step run died" cause.

rollback: remove the hook line from .claude/settings.json and delete .claude/hooks/no_bg_runs.py.
decision: accepted by the human on 2026-10-24
