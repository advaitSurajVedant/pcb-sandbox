#!/usr/bin/env python3
"""Stop / SubagentStop hook: a role that changed files must leave a handoff before it stops.

The handoff (comms/handoffs/<role>/...) is what lets the next session start from a 25-line note
instead of re-reading the code and logs. Blocks at most once per stop attempt (stop_hook_active),
never applies to the human's own session or to helper subagents (Explore, summarizer, ...).
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]).resolve()
CFG = json.loads((ROOT / ".claude/hooks/ownership.json").read_text())
IGNORE = ("runs/", "comms/handoffs/", "comms/ops/", "journal/", ".claude/agent-memory/", "playbooks/stats.json",
          ".beads/", "graphify-out/", "uv.lock")


def changed_since(start: float) -> list:
    try:
        out = subprocess.run(["git", "status", "--porcelain=v1", "-uall"], cwd=ROOT,
                             capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    paths = []
    for line in out.splitlines():
        path = line[3:].split(" -> ")[-1].strip('"')
        if path.startswith(IGNORE):
            continue
        p = ROOT / path
        if p.exists() and p.stat().st_mtime >= start:
            paths.append(path)
    return paths


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)
    if data.get("stop_hook_active"):
        sys.exit(0)
    roles = CFG["roles"]
    agent = data.get("agent_type")
    if data.get("hook_event_name") == "SubagentStop":
        if agent not in roles:
            sys.exit(0)  # helper subagents return summaries, not handoffs
        role = agent
    else:
        role = os.environ.get("PCB_ROLE") or (agent if agent in roles else None)
    if role is None:
        sys.exit(0)
    marker = ROOT / "runs/state/sessions" / f"{data.get('session_id')}.start"
    if not marker.exists():
        sys.exit(0)
    start = float(marker.read_text().strip() or 0)
    work = changed_since(start)
    if not work:
        sys.exit(0)
    folder = ROOT / ("comms/ops" if role == "supervisor" else f"comms/handoffs/{role}")  # the ops report is its handoff
    wrote = folder.is_dir() and any(p.stat().st_mtime >= start for p in folder.glob("*.md"))
    if wrote:
        sys.exit(0)
    print(json.dumps({
        "decision": "block",
        "reason": (f"You changed {len(work)} file(s) (e.g. {', '.join(work[:3])}) but left no handoff. "
                   + ("Write your ops report comms/ops/<date>-<cycle>.md and comms/ops/verdict.json, then stop."
                      if role == "supervisor" else
                      f"Use the handoff skill: write comms/handoffs/{role}/<date>-<task>.md (<= 25 lines), "
                      f"close or update the bd task, then stop.")),
    }))


if __name__ == "__main__":
    main()
