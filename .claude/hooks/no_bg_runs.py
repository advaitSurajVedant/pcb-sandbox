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
runs_script = re.search(r"\b(uv run|python3?|tools/freerouting|java -jar|bash|sh|make)\b|\.sh\b|(^|[\s;&|(])(\./)?scripts/", cmd)
shell_bg = re.search(r"(^|[^&>|])&(\s|$|;)", cmd) or re.search(r"\b(nohup|setsid|disown)\b", cmd)
if ti.get("run_in_background") or (runs_script and shell_bg):
    print("Blocked: a run started in the background inside a step dies when the step ends (lost 5 times since 10-07). "
          "Under ~10 min: run it in the foreground. Longer: tools/gpu-run <name> <cmd>, end the step, read it next step "
          "(tools/gpu-run --status <id>).", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
