---
name: plan-launcher-has-no-help-flag
description: Builder launchers in router/ (e.g. e365_launch.py) take no args; "--help" runs the job inside the lead's step
metadata:
  type: feedback
---
Never check a builder launcher with `uv run python <launcher> --help`: router/*_launch*.py files have fixed args and
no argparse, so --help starts the real run (11-04 PLAN 185802: e365_launch.py ran ~2 min, killed with pkill, left an
empty rows.jsonl + work_root the builder must clear).
**Why:** the [[plan-trainer-start-by-path-before-launch]] check assumes argparse.
**How to apply:** for launchers, `rg -n argparse <file>` first; if none, syntax-check with python3 -c "import ast; ast.parse(open(f).read())".
