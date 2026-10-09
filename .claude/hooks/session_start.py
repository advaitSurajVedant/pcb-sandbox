#!/usr/bin/env python3
"""SessionStart hook: inject a compact briefing so agents don't re-read files to find their bearings.

Prints (plain stdout is added to Claude's context, capped by Claude Code at 10,000 characters):
  status header, the Now/Next sections of STATUS.md, the method-lines table (comms/plans/methods.md),
  ready beads tasks for the role, the playbook index for the role, and the head of the role's last handoff.
Also records the session start time for stop_check.py. Runs on startup, resume, clear and compact.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]).resolve()
CFG = json.loads((ROOT / ".claude/hooks/ownership.json").read_text())
MAX_CHARS = 9000


def run(cmd, timeout=8):
    try:
        out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def status_sections(names=("Now", "Next"), max_lines=25):
    path = ROOT / "STATUS.md"
    if not path.exists():
        return []
    keep, lines = False, []
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            keep = line[3:].strip() in names
        if keep and line.strip():
            lines.append(line)
    return lines[:max_lines]


def method_lines(max_rows=6, width=150):
    """The lead's method-lines table (comms/plans/methods.md): header and rows, without the separator row."""
    try:
        text = (ROOT / "comms/plans/methods.md").read_text(errors="replace")
    except OSError:
        return []
    rows, started = [], False
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            if started:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not started:
            started = {"line", "status"} <= {c.lower() for c in cells}
            if not started:
                continue
        elif all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(" | ".join(cells))
    if len(rows) < 2:
        return []
    out = [r if len(r) <= width else r[: width - 1] + "…" for r in rows[: max_rows + 1]]
    if len(rows) > max_rows + 1:
        out.append(f"(+{len(rows) - max_rows - 1} more in the ledger)")
    return out


def last_handoff(role, max_lines=12):
    folder = ROOT / "comms/handoffs" / (role or "")
    if not role or not folder.is_dir():
        return None, []
    files = sorted(folder.glob("*.md"), key=lambda p: p.stat().st_mtime)
    if not files:
        return None, []
    return files[-1], files[-1].read_text().splitlines()[:max_lines]


def playbook_index(role, max_n=25):
    try:  # load tools/pb.py by path: no sys.path changes, so nothing in tools/ can shadow a stdlib module
        spec = importlib.util.spec_from_file_location("pcb_playbooks", ROOT / "tools/pb.py")
        pb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pb)
        return pb.index_lines(role=role, max_n=max_n)
    except Exception as exc:  # the briefing must never fail the session
        return [f"(playbook index unavailable: {exc.__class__.__name__})"]


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        data = {}
    role = os.environ.get("PCB_ROLE") or (data.get("agent_type") if data.get("agent_type") in CFG["roles"] else None)
    sid = data.get("session_id")
    if sid:
        marker = ROOT / "runs/state/sessions" / f"{sid}.start"
        marker.parent.mkdir(parents=True, exist_ok=True)
        if not marker.exists():
            marker.write_text(str(time.time()))

    head = run(["git", "log", "-1", "--format=%h %s"])[:80]
    rfcs = [p for p in (ROOT / "comms/rfc").glob("*.md")] if (ROOT / "comms/rfc").is_dir() else []
    open_rfcs = [p for p in rfcs if "status: open" in p.read_text()[:400]]
    out = [f"[pcb-sandbox] role: {role or 'human session'} · {time.strftime('%Y-%m-%d %H:%M')} · "
           f"HEAD {head or '-'} · open RFCs: {len(open_rfcs)}"]

    status = status_sections()
    if status:
        out += ["", "STATUS.md (Now/Next):"] + status

    methods = method_lines()
    if methods:
        out += ["", "Method lines (comms/plans/methods.md; rules in program.md):"] + methods

    bd_cmd = ["bd", "ready", "-n", "5"] + (["-l", f"role:{role}"] if role else [])
    ready = "\n".join(line for line in run(bd_cmd).splitlines()  # keep issue lines and the count, drop tips/legend
                      if (line and line[0] in "○◐●✓❄") or line.startswith("Ready:"))
    out += ["", f"Ready tasks ({' '.join(bd_cmd)}):", ready or "(none, or bd not initialised)"]

    pbs = playbook_index(role)
    out += ["", f"Playbooks for {role or 'all roles'} (tools/pb.py list --all for the rest):"]
    out += pbs or ["(none yet)"]

    path, lines = last_handoff(role)
    if path:
        out += ["", f"Your last handoff: {path.relative_to(ROOT)}"] + lines

    out += ["", "Lookup order: playbooks → bd search → your memory/handoff → graphify query → "
                "docs/INDEX.md → rg / Read with offset+limit. Noisy commands: tools/q."]
    text = "\n".join(out)
    print(text[:MAX_CHARS])


if __name__ == "__main__":
    main()
