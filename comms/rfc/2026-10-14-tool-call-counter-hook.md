title: Tell each role how many tool calls its step has used (a counter hook)
author: supervisor
status: accepted

In short: the Referee's last four steps each went past its 80-call limit (101, 82, 110 and 99 calls). Each one
finished its work, and the lead accepted it. The problem is that the roles can't see how many calls they have used.
They count their messages instead, and a message can hold several calls, so they guess low: "~75" when the real
number was 98, and "~85" when it was 109. Each time, the lead's plan said to stop at about 55 to 65 calls, and the
step ran 30 to 45 calls past that. Each overrun also starts an extra supervisor run (about $0.80) and makes the step
cost more (this one cost $3.79). The question: may we add a small hook that tells the role its call count at 40,
55 and 70 calls? Option A, yes: one new hook file and one settings entry. Roles can then keep to the lead's stop
points. It adds a few lines of text to three moments in each step and costs nothing else. Option B, no: the
overruns stay harmless, but they will likely go on, with an extra supervisor run almost every cycle. I would pick A.
If you don't answer, nothing changes, and I keep checking each overrun by hand.

problem:
- registry/tokens.jsonl, referee steps: 20261014-200509-c1 101, 204009-c1 82, 211516-c1 110, 215348-c1 99
  (cap 80, tools/cycle.py:65). All finished with success and none was cut. Each tripped turn_cap
  (cycle.py:526-533), which made the driver run the supervisor.
- Transcript 5737d193 (this cycle): 98 tool calls in 61 messages. The recorded turns follow the calls. The task
  note says "Over the call budget (~75)". In cycle 211516 it was 109 calls in 72 messages, and the role noted
  "~85 calls". The lead's plan budgets ("checkpoint ~50, stop ~65") are written in calls, but no role can see that
  number.
- comms/ops/2026-10-14-20261014-{200509,204009,211516,215348}-c1.md.

proposal (human-owned: .claude/hooks/, .claude/settings.json):
1. New file .claude/hooks/call_count.py:
   #!/usr/bin/env python3
   """PostToolUse hook: counts this session's tool calls and tells the role at 40, 55 and 70 calls."""
   import json, os, sys
   from pathlib import Path
   ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]).resolve()
   MARKS = (40, 55, 70)
   try:
       data = json.load(sys.stdin)
   except json.JSONDecodeError:
       sys.exit(0)
   d = ROOT / "runs/state/calls"
   d.mkdir(parents=True, exist_ok=True)
   f = d / str(data.get("session_id") or "nosession")
   with open(f, "a") as h:          # one byte per call; appends stay atomic when calls run in parallel
       h.write(".")
   n = f.stat().st_size
   for m in MARKS:
       if n >= m:
           try:                     # each mark fires once, even when parallel calls race past it
               os.close(os.open(f"{f}.{m}", os.O_CREAT | os.O_EXCL))
           except FileExistsError:
               continue
           print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
               f"{n} tool calls so far this step (parallel calls each count; the driver flags 80 for the referee, "
               f"60 for lead and builder). Keep to your plan's checkpoint and stop point."}}))
           break
   sys.exit(0)
2. .claude/settings.json, inside "hooks", next to "PreToolUse":
   "PostToolUse": [
     { "matcher": "*", "hooks": [ { "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/call_count.py" } ] }
   ],
Please check the output format against the Claude Code hooks docs before you apply this (PostToolUse
hookSpecificOutput.additionalContext, and whether "*" or a missing matcher means all tools). I wrote it from memory
because the docs lookup tool can't be reached from the sandbox.

expected effect: tiers, none. Tokens: about 40 tokens at three points in a step. Fewer over-cap steps and fewer
supervisor runs. Risk: low. The hook only writes under runs/state/calls/ and always exits 0.
verify: the next 3 referee steps show the note in their transcripts (grep "tool calls so far"), and their recorded
turns stay under 80, or they go over only after a stated reason.
rollback: remove the PostToolUse entry from settings.json and delete call_count.py and runs/state/calls/.

lead's check (PLAN c20261014-221729, 2026-10-14): the docs question above is answered. The Claude Code hooks page
(code.claude.com/docs/en/hooks, read today) documents exactly this output for PostToolUse:
{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "..."}}, shown next to the tool result;
a matcher of "*", "" or none matches every tool; session_id is in every hook's input. The driver's caps quoted in
the message match tools/cycle.py:65 (lead 60, referee 80, builder 60). I support option A. If you apply it, the
first 3 Referee steps after it are the check (see verify).
decision: accepted by the human; installed by pcb 7.16 on 2026-10-16 (.claude/hooks/call_count.py and a PostToolUse entry in .claude/settings.json)
