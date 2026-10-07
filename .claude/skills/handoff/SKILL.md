---
name: handoff
description: End-of-task handoff so the next agent (or your next session) starts from a 25-line note instead of re-reading code and logs. Use whenever you finish or pause a task.
---
1. Write comms/handoffs/<role>/<YYYY-MM-DD>-<task-id>.md, at most 25 lines:

       task: <bd id> <title>          status: done | partial | blocked
       did: 3-6 concrete bullets, past tense
       results: numbers + where they live (run card, report path); own numbers marked "informational"
       files: paths changed, one line
       commands that worked: exact, copy-pasteable
       dead ends: one line each, what failed and why
       next: the single next step, executable by a fresh agent

2. Done: `bd close <id> -r "<one-line outcome>; handoff: <path>"`. Partial or blocked: leave it open and record
   the handoff path on the issue (see `bd update --help` for the notes/comment flag).
3. Add at most 3 durable lessons to your agent memory (.claude/agent-memory/<role>/MEMORY.md). Edit in place,
   merge duplicates, keep the file under 150 lines.
4. If you followed a playbook: `tools/pb.py used <name> ok|fail`, and vote on the bullets you relied on:
   `tools/pb.py vote <bullet-id> up|down`.
5. If you did a multi-step procedure that will recur and no playbook covers it, run the write-playbook skill.
