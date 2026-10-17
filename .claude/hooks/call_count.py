#!/usr/bin/env python3
"""PostToolUse hook, installed by pcb 7.16 for the request comms/rfc/2026-10-14-tool-call-counter-hook.md (approved by
the human): counts the tool calls of this session's step and tells the agent its count at 40, 55 and 70 calls and at
its role's limit (the cycle driver flags 60 for the lead and the builder, 80 for the Referee), then every 10 calls past
it. Counts live in runs/state/calls/<session>.n, one byte per call, so parallel calls each count. It never blocks a
call and always exits 0."""
import json
import os
import sys
import time
from pathlib import Path

CAPS = {"lead": 60, "builder": 60, "referee": 80, "supervisor": 30}


def main():
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        return
    sid = str(data.get("session_id") or "")
    if not sid or len(sid) > 120 or not all(c.isalnum() or c in "-_" for c in sid):
        return
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
    d = root / "runs/state/calls"
    try:
        d.mkdir(parents=True, exist_ok=True)
        f = d / f"{sid}.n"
        fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        try:
            os.write(fd, b".")
        finally:
            os.close(fd)
        n = f.stat().st_size
    except OSError:
        return
    if n == 1:   # a new step: forget the counts of steps older than two days
        cut = time.time() - 2 * 86400
        for old in d.iterdir():
            try:
                if old.stat().st_mtime < cut:
                    old.unlink()
            except OSError:
                pass
    role = os.environ.get("PCB_ROLE") or ""
    try:
        cap = int(os.environ.get("PCB_CALL_CAP") or CAPS.get(role, 60))
    except ValueError:
        cap = 60
    marks = sorted({40, 55, 70, cap} | {cap + 10 * k for k in range(1, 30)})
    due = [m for m in marks if m <= n]
    if not due:
        return
    m = due[-1]
    try:   # each mark once, even when parallel calls pass it together
        os.close(os.open(d / f"{sid}.m{m}", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644))
    except OSError:
        return
    who = f"the {role}" if role else "this session"
    if n >= cap:
        msg = (f"{n} tool calls so far in this step (each parallel call counts): at or past the limit of {cap} for "
               f"{who}. Finish the item you are on, write your handoff and end the step.")
    else:
        msg = (f"{n} tool calls so far in this step (each parallel call counts; the driver flags {cap} for {who}). "
               "Keep to your plan's checkpoint and stop point.")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": msg}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 - a counter must never get in the way
        pass
    sys.exit(0)
