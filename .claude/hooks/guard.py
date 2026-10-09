#!/usr/bin/env python3
"""PreToolUse guard for Read/Edit/Write/MultiEdit/NotebookEdit.

1. Read: blocks whole reads of huge files and of formats that should be summarized by a tool
   (boards, DSN/SES, checkpoints), and points the agent to the cheaper way.
2. Edit/Write: enforces each role's write area (.claude/hooks/ownership.json). The role comes from
   PCB_ROLE (set by tools/cycle.py) or from agent_type when a role subagent runs interactively.
   A human-driven main session (no role) is not restricted here. Shell writes are not seen by this hook;
   tools/cycle.py checks and reverts those after every unattended step.
Exit code 2 blocks the call; stderr is shown to Claude.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]).resolve()
CFG = json.loads((ROOT / ".claude/hooks/ownership.json").read_text())


def block(msg: str) -> None:
    print(msg, file=sys.stderr)
    sys.exit(2)


def rel(path: str):
    """Repo-relative POSIX path, or None if outside the repo."""
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    try:
        return p.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return None


def role_of(data: dict):
    role = os.environ.get("PCB_ROLE")
    if role:
        return role
    agent = data.get("agent_type")
    return agent if agent in CFG["roles"] else None


def under(path: str, prefixes, role) -> bool:
    for pre in prefixes:
        pre = pre.replace("{role}", role or "_none_")
        if pre.endswith("/"):
            if path.startswith(pre):
                return True
        elif path == pre:
            return True
    return False


def check_read(ti: dict) -> None:
    rg = CFG["read_guard"]
    fp = ti.get("file_path") or ""
    p = Path(os.path.expanduser(fp))
    if not p.is_absolute():
        p = ROOT / p
    resolved = str(p.resolve())
    for d in rg.get("deny_prefixes", []):
        base = str(Path(os.path.expanduser(d)).resolve())   # ~ works, symlinks too
        if resolved == base or resolved.startswith(base.rstrip("/") + "/"):
            block(f"Blocked: {fp} is off-limits (test set). Hidden-test answers come only from tools/holdout, run by "
                  f"the Referee at the milestones program.md names; test-set results from the human-run test suite.")
    if not p.is_file():
        return  # let the Read tool report missing files itself
    if p.suffix.lower() in rg.get("exempt_ext", []):
        return  # images and PDFs are read page- or image-wise by the Read tool
    limit = ti.get("limit")
    limit = int(limit) if limit not in (None, "") else None
    ext = p.suffix.lower()
    hint = rg.get("hints", {}).get(ext, "a summarizer script or rg -n")
    peek = int(rg.get("peek_lines", 200))
    if ext in rg["never_read_ext"] and not (limit and limit <= peek):
        block(f"Blocked: don't Read {ext} files whole ({p.name}). Use: {hint}. "
              f"For a targeted peek pass offset and limit <= {peek}.")
    max_lines = int(rg["max_lines"])
    if limit is not None:
        if limit > max_lines:
            block(f"Blocked: limit {limit} is above {max_lines} lines. Read the part you need (find it first: "
                  f"rg -n, docs/INDEX.md, graphify query).")
        return
    size = p.stat().st_size
    if size > int(rg["max_bytes"]):
        block(f"Blocked: {p.name} is {size // 1024} KB. Read a range with offset/limit after locating it "
              f"(rg -n '<pattern>' {fp}, docs/INDEX.md for docs, graphify query for code). Hint: {hint}")
    if size > max_lines:  # a file with more than max_lines lines has at least that many bytes
        with p.open("rb") as fh:
            n = sum(1 for _ in fh)
        if n > max_lines:
            block(f"Blocked: {p.name} has {n} lines (> {max_lines}). Read with offset/limit after locating "
                  f"the section (rg -n, docs/INDEX.md, graphify query).")


def check_write(ti: dict, role) -> None:
    if role is None:
        return  # human-supervised session
    fp = ti.get("file_path") or ti.get("notebook_path") or ""
    r = rel(fp)
    if r is None:
        block(f"Blocked: {fp} is outside the repository.")
    if under(r, CFG["protected"], role):
        block(f"Blocked: {r} is human-owned. Propose the change with the write-rfc skill (comms/rfc/).")
    if under(r, CFG["roles"].get(role, []), role) or under(r, CFG["shared"], role):
        return
    owners = [name for name, areas in CFG["roles"].items() if under(r, areas, name)]
    owner = owners[0] if owners else "nobody (ask the lead)"
    block(f"Blocked: {r} is outside the {role} area (owner: {owner}). "
          f"Write an RFC (comms/rfc/) or a bd task for the owner instead.")


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        sys.exit(0)  # never break the session on malformed input
    tool = data.get("tool_name", "")
    ti = data.get("tool_input") or {}
    if tool == "Read":
        check_read(ti)
    elif tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        check_write(ti, role_of(data))
    sys.exit(0)


if __name__ == "__main__":
    main()
