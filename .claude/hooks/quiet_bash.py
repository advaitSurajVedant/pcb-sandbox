#!/usr/bin/env python3
"""PreToolUse hook for Bash: routes known noisy commands through tools/q.

tools/q saves the full output to runs/logs/ and shows Claude only the exit code, error lines and
the tail, so a 5,000-line pytest or Freerouting log costs a few hundred tokens instead of many
thousands. Only simple commands are rewritten (no pipes, redirects, ';' or '&&'), and only when
they start with a prefix from .claude/hooks/ownership.json "quiet_prefixes". Append '# full' to a
command to opt out. Output format follows the PreToolUse updatedInput example in the Claude Code
docs (costs page).
"""
import json
import os
import re
import shlex
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]).resolve()
CFG = json.loads((ROOT / ".claude/hooks/ownership.json").read_text())
Q = str(ROOT / "tools/q")
COMPOUND = re.compile(r"[|;&<>`]|\$\(")


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)
    if data.get("tool_name") != "Bash":
        sys.exit(0)
    ti = data.get("tool_input") or {}
    cmd = (ti.get("command") or "").strip()
    if not cmd or "# full" in cmd or COMPOUND.search(cmd):
        sys.exit(0)
    first = cmd.split()[0]
    if first.endswith("tools/q"):
        sys.exit(0)
    if not any(cmd == p or cmd.startswith(p + " ") for p in CFG.get("quiet_prefixes", [])):
        sys.exit(0)
    new_input = dict(ti)
    new_input["command"] = f"{shlex.quote(Q)} {cmd}"
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "allow",
        "updatedInput": new_input,
    }}))


if __name__ == "__main__":
    main()
