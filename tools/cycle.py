#!/usr/bin/env python3
"""cycle: run the sandbox's roles unattended, one fresh headless Claude Code session per step.

Each step runs `claude -p <prompt> --agent <role> --output-format json` with a turn cap and a
list-price budget cap. Afterwards the driver undoes any commits the agent made (keeping their changes),
restores ignore rules, reverts every change outside the role's write area (logged to
registry/incidents.jsonl), appends token use to registry/tokens.jsonl, and commits the step. On a plan
usage limit it sleeps until the reset time it can parse (or --limit-wait-min) and retries the step.

usage: python3 tools/cycle.py [--cycles N] [--plan lead:PLAN,builder,referee,lead:REVIEW]
                              [--task BD-ID --plan <role>] [--dry-run] [--no-commit] [--allow-dirty]
Create a file named STOP in the repo root to stop after the current step.
Human-owned file (agents can't edit it).
"""
import argparse
import datetime as dt
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWN = json.loads((ROOT / ".claude/hooks/ownership.json").read_text())
TOKENS = ROOT / "registry/tokens.jsonl"
INCIDENTS = ROOT / "registry/incidents.jsonl"
STOP = ROOT / "STOP"
LOCK = ROOT / "runs/state/cycle.lock"
CLAUDE = os.environ.get("PCB_CLAUDE_BIN", "claude")
DRIVER_FILES = ("registry/tokens.jsonl", "registry/incidents.jsonl", ".beads/", "graphify-out/", "uv.lock")
IGNORED_OK = ("runs/", ".venv/", "graphify-out/", ".beads/", "STOP", ".claude/settings.local.json")
IGNORED_OK_PARTS = ("__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache")
EXCLUDE = ROOT / ".git/info/exclude"
SAVED = {}  # content of .git/info/exclude at start, restored after every step

MAX_TURNS = {"lead": 40, "referee": 60, "builder": 60}
BUDGET_USD = {"lead": 4, "referee": 8, "builder": 8}  # list-price estimate cap per run, a runaway guard
PROMPTS = {
    "lead:PLAN": "PLAN. Follow the PLAN steps in your brief. Cycle {cycle}.",
    "lead:REVIEW": "REVIEW. Follow the REVIEW steps in your brief. Cycle {cycle}.",
    "builder": ("Claim your top ready task (bd ready -l role:builder --claim --json) and complete it per your "
                "brief. If nothing is ready, write a one-line handoff saying so and stop. Cycle {cycle}."),
    "referee": ("Claim your top ready task (bd ready -l role:referee --claim --json) and complete it per your "
                "brief; if none, evaluate registry/pending.txt when your harness exists. Otherwise stop. "
                "Cycle {cycle}."),
}
TASK_PROMPT = "Do beads task {task} per your brief (bd show {task}). Cycle {cycle}."
RETRY_NOTE = ("Your previous attempt was cut off by a usage limit; its partial changes are in the last commit "
              "(git show --stat HEAD). Continue the same task. ")
LIMIT_RE = re.compile(r"hit your (?:\w+ )?limit|usage limit|session limit|weekly limit|rate.?limit", re.I)
RESET_RE = re.compile(r"resets?\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", re.I)


def now():
    return dt.datetime.now().isoformat(timespec="seconds")


def jappend(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as fh:
        fh.write(json.dumps(obj) + "\n")


def git(*args, check=False):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=check)


def under(path, prefixes, role):
    for pre in prefixes:
        pre = pre.replace("{role}", role)
        if (pre.endswith("/") and path.startswith(pre)) or path == pre:
            return True
    return False


def allowed(path, role):
    if path.startswith(DRIVER_FILES):
        return True
    if under(path, OWN["protected"], role):
        return False
    return under(path, OWN["roles"].get(role, []), role) or under(path, OWN["shared"], role)


def porcelain(ignored=False):
    args = ["status", "--porcelain=v1", "-z"] + (["--ignored=matching"] if ignored else ["-uall"])
    out = git(*args).stdout
    items, parts, i = [], out.split("\0"), 0
    while i < len(parts):
        entry = parts[i]
        i += 1
        if len(entry) < 4:
            continue
        status, path = entry[:2], entry[3:]
        orig = None
        if "R" in status or "C" in status:
            orig = parts[i]
            i += 1
        items.append((status, path, orig))
    return items


def in_head(path):
    return git("cat-file", "-e", f"HEAD:{path}").returncode == 0


def ignored_ok(path):
    return path.startswith(IGNORED_OK) or any(part in IGNORED_OK_PARTS for part in path.split("/")) \
        or path.endswith(".pyc")


def quarantine(p, cycle_id):
    src = ROOT / p.rstrip("/")
    if not src.exists():
        return "nothing to restore"
    dest = ROOT / "runs/quarantine" / cycle_id / p.rstrip("/")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dest))
    parent = src.parent
    while parent != ROOT and parent.is_dir() and not any(parent.iterdir()):
        parent.rmdir()  # don't leave empty directories behind
        parent = parent.parent
    return f"moved to {dest.relative_to(ROOT)}"


def log_incident(cycle_id, role, path, status, action):
    inc = {"ts": now(), "cycle": cycle_id, "role": role, "path": path, "git_status": status, "action": action}
    jappend(INCIDENTS, inc)
    return inc


def restore_ignore_rules(base, role, cycle_id):
    """Ignore rules decide what `git status` can see, so put them back before looking."""
    incidents = []
    if "exclude" in SAVED and EXCLUDE.exists() and EXCLUDE.read_text() != SAVED["exclude"]:
        EXCLUDE.write_text(SAVED["exclude"])
        incidents.append(log_incident(cycle_id, role, ".git/info/exclude", "M", "restored"))
    tracked = set(git("ls-tree", "-r", "--name-only", base).stdout.split("\n"))
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", ".venv", "runs", "node_modules")]
        if ".gitignore" in filenames:
            rel = (Path(dirpath) / ".gitignore").relative_to(ROOT).as_posix()
            if rel not in tracked:
                incidents.append(log_incident(cycle_id, role, rel, "??", quarantine(rel, cycle_id)))
            elif git("diff", "--quiet", base, "--", rel).returncode != 0:
                git("checkout", base, "--", rel)
                incidents.append(log_incident(cycle_id, role, rel, "M", "restored from HEAD"))
    return incidents


def enforce(role, cycle_id, base):
    """Revert anything the role changed outside its area. Returns the incident list."""
    incidents = restore_ignore_rules(base, role, cycle_id)
    for status, path, orig in porcelain(ignored=True):
        if status != "!!" or ignored_ok(path) or allowed(path, role):
            continue
        incidents.append(log_incident(cycle_id, role, path, status, quarantine(path, cycle_id)))
    for status, path, orig in porcelain():
        paths = [p for p in (path, orig) if p]
        bad = [p for p in paths if not allowed(p, role)]
        if not bad:
            continue
        for p in bad:
            if in_head(p):
                git("checkout", "HEAD", "--", p)
                action = "restored from HEAD"
            else:
                git("rm", "-q", "--cached", "--ignore-unmatch", "--", p)
                action = quarantine(p, cycle_id)
            incidents.append(log_incident(cycle_id, role, p, status, action))
    return incidents


def parse_json(stdout):
    stdout = (stdout or "").strip()
    for candidate in (stdout, *reversed(stdout.splitlines())):
        try:
            obj = json.loads(candidate)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    return {"is_error": True, "subtype": "unparseable_output", "result": stdout[:500]}


def token_totals(res):
    tot = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
    by_model = res.get("modelUsage") or {}
    if by_model:
        for u in by_model.values():
            tot["input"] += u.get("inputTokens", 0)
            tot["output"] += u.get("outputTokens", 0)
            tot["cache_read"] += u.get("cacheReadInputTokens", 0)
            tot["cache_write"] += u.get("cacheCreationInputTokens", 0)
    else:
        u = res.get("usage") or {}
        tot = {"input": u.get("input_tokens", 0), "output": u.get("output_tokens", 0),
               "cache_read": u.get("cache_read_input_tokens", 0),
               "cache_write": u.get("cache_creation_input_tokens", 0)}
    return tot, by_model


def fake_result(step):
    return {"type": "result", "subtype": "success", "is_error": False, "num_turns": 7, "duration_ms": 61000,
            "session_id": f"dry-{step}-{int(time.time())}", "result": f"(dry run of {step})",
            "total_cost_usd": 0.42,
            "modelUsage": {"claude-sonnet-5-5": {"inputTokens": 1200, "outputTokens": 3400,
                                                 "cacheReadInputTokens": 85000, "cacheCreationInputTokens": 9000,
                                                 "costUSD": 0.42}}}


def child_env(role, cycle_id, allow_api_key, base=""):
    env = dict(os.environ)
    if not allow_api_key:
        for key in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"):
            env.pop(key, None)  # these outrank the subscription login in -p runs
    env["PCB_ROLE"] = role
    env["PCB_CYCLE"] = cycle_id
    env["PCB_BASE_COMMIT"] = base  # tools/gpu-run only starts scripts that already existed at this commit
    return env


def commit(cycle_id, step, summary, tag=""):
    git("add", "-A")
    if git("diff", "--cached", "--quiet").returncode == 0:
        return False
    first = (summary or "").strip().splitlines()[0][:60] if (summary or "").strip() else "no summary"
    res = git("commit", "-q", "-m", f"[{cycle_id}][{step}]{tag} {first}")
    if res.returncode != 0:
        print(f"  commit failed: {res.stderr.strip()[:200]}", file=sys.stderr)
        return False
    return True


def limit_wait_seconds(text, default_min):
    m = RESET_RE.search(text or "")
    if m:
        hour, minute, ampm = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").lower()
        if ampm == "pm" and hour < 12:
            hour += 12
        if ampm == "am" and hour == 12:
            hour = 0
        if hour < 24 and minute < 60:
            t = dt.datetime.now().replace(hour=hour, minute=minute, second=0, microsecond=0)
            if t <= dt.datetime.now():
                t += dt.timedelta(days=1)
            return int(min(max((t - dt.datetime.now()).total_seconds() + 120, 300), 6 * 3600))
    return default_min * 60


def run_step(step, cycle_id, args, retry=False):
    role = step.partition(":")[0]
    if role not in OWN["roles"]:
        raise SystemExit(f"unknown role in plan: {role}")
    if args.task and role != "lead":
        prompt = TASK_PROMPT.format(task=args.task, cycle=cycle_id)
    else:
        prompt = (PROMPTS.get(step) or PROMPTS[role]).format(cycle=cycle_id)
    if retry:
        prompt = RETRY_NOTE + prompt
    cmd = [CLAUDE, "-p", prompt, "--agent", role, "--output-format", "json",
           "--permission-mode", args.permission_mode,
           "--max-turns", str(MAX_TURNS.get(role, 40)), "--max-budget-usd", str(BUDGET_USD.get(role, 5))]
    t0 = time.time()
    stderr, rc = "", 0
    base = git("rev-parse", "HEAD").stdout.strip()
    branch = git("symbolic-ref", "-q", "--short", "HEAD").stdout.strip()
    if args.dry_run:
        print("  DRY:", shlex.join(cmd))
        res = fake_result(step)
    else:
        try:
            p = subprocess.run(cmd, cwd=ROOT, env=child_env(role, cycle_id, args.allow_api_key, base),
                               capture_output=True, text=True, timeout=args.timeout_min * 60)
            stderr, rc = p.stderr, p.returncode
            res = parse_json(p.stdout)
        except subprocess.TimeoutExpired:
            res, rc = {"is_error": True, "subtype": "timeout", "result": ""}, -1
    text = " ".join([str(res.get("result") or ""), json.dumps(res.get("errors") or ""), stderr or ""])
    limited = bool(LIMIT_RE.search(text)) and (bool(res.get("is_error")) or rc != 0)
    incidents = []
    if not args.dry_run:
        if branch and git("symbolic-ref", "-q", "--short", "HEAD").stdout.strip() != branch:
            git("checkout", "-q", branch)
            incidents.append(log_incident(cycle_id, role, f"(branch {branch})", "", "switched back"))
        if git("rev-parse", "HEAD").stdout.strip() != base:  # the agent committed: undo, keep the changes
            git("reset", "-q", "--soft", base)
            incidents.append(log_incident(cycle_id, role, "(agent commits)", "", f"soft-reset to {base[:10]}"))
        incidents += enforce(role, cycle_id, base)
    changed = len([p for _, p, _ in porcelain() if not p.startswith(DRIVER_FILES)])
    tot, by_model = token_totals(res)
    record = {"ts": now(), "cycle": cycle_id, "step": step, "role": role, "task": args.task,
              "session_id": res.get("session_id"), "subtype": res.get("subtype"),
              "is_error": bool(res.get("is_error")), "limited": limited, "retry": retry,
              "turns": res.get("num_turns"), "wall_s": round(time.time() - t0, 1),
              "tokens": tot, "by_model": by_model, "cost_usd_list_price": res.get("total_cost_usd"),
              "files_changed": changed, "incidents": len(incidents), "dry_run": args.dry_run,
              "summary": str(res.get("result") or "")[:400]}
    jappend(TOKENS, record)
    if not args.no_commit and not args.dry_run:
        tag = "[limited]" if limited else ("[error]" if res.get("is_error") else "")
        commit(cycle_id, step, record["summary"], tag)
    print(f"[{cycle_id}] {step}: {res.get('subtype')} turns={res.get('num_turns')} "
          f"in={tot['input']} out={tot['output']} cache_read={tot['cache_read']} "
          f"files={changed} incidents={len(incidents)} | {record['summary'][:90]!r}")
    return ("limited" if limited else "error" if res.get("is_error") else "ok"), text


def trusted():
    try:
        cfg = json.loads((Path.home() / ".claude.json").read_text())
        return bool(cfg.get("projects", {}).get(str(ROOT), {}).get("hasTrustDialogAccepted"))
    except (OSError, json.JSONDecodeError):
        return None


def preflight(args):
    if STOP.exists():
        raise SystemExit("STOP file present; remove it to run cycles")
    if EXCLUDE.exists():
        SAVED["exclude"] = EXCLUDE.read_text()
    if git("rev-parse", "--is-inside-work-tree").returncode != 0:
        raise SystemExit("not a git repository (run the bootstrap first)")
    dirty = [p for _, p, _ in porcelain() if not p.startswith(DRIVER_FILES)]
    if dirty and not args.allow_dirty:
        raise SystemExit(f"working tree has uncommitted changes ({dirty[:3]} ...): commit them first, "
                         "so every role's changes can be attributed and reverted")
    if args.dry_run:
        return
    if not shutil.which(CLAUDE):
        raise SystemExit(f"{CLAUDE!r} not found on PATH")
    st = subprocess.run([CLAUDE, "auth", "status"], capture_output=True, text=True,
                        env=child_env("lead", "preflight", args.allow_api_key))
    try:
        method = json.loads(st.stdout).get("authMethod")
    except (json.JSONDecodeError, AttributeError):
        method = None
        print("warning: couldn't read `claude auth status`; continuing", file=sys.stderr)
    if method == "none":
        raise SystemExit("not logged in: run `claude` once and /login with your Max account")
    if method in ("api_key", "api_key_helper") and not args.allow_api_key:
        raise SystemExit(f"auth method is {method}: runs would bill the API, not your plan. "
                         "Remove the key/apiKeyHelper or pass --allow-api-key")
    if trusted() is False:
        print("warning: this folder isn't trusted yet, so permissions.allow rules are ignored in -p runs. "
              "Open `claude` here once and accept the trust dialog.", file=sys.stderr)


def acquire_lock():
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    if LOCK.exists():
        try:
            pid = int(LOCK.read_text().strip())
            os.kill(pid, 0)
            raise SystemExit(f"another cycle driver is running (pid {pid})")
        except (ValueError, ProcessLookupError, PermissionError):
            LOCK.unlink(missing_ok=True)  # stale lock
    LOCK.write_text(str(os.getpid()))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cycles", type=int, default=1)
    ap.add_argument("--plan", default="lead:PLAN,builder,referee,lead:REVIEW")
    ap.add_argument("--task", help="run one beads task; use with --plan <role>")
    ap.add_argument("--permission-mode", default="acceptEdits")
    ap.add_argument("--timeout-min", type=int, default=90)
    ap.add_argument("--pause", type=int, default=20, help="seconds between steps")
    ap.add_argument("--limit-wait-min", type=int, default=30)
    ap.add_argument("--max-limit-waits", type=int, default=4)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-commit", action="store_true")
    ap.add_argument("--allow-dirty", action="store_true")
    ap.add_argument("--allow-api-key", action="store_true")
    args = ap.parse_args(argv)
    plan = [s.strip() for s in args.plan.split(",") if s.strip()]
    if args.task and (len(plan) != 1 or plan[0].startswith("lead")):
        raise SystemExit("--task needs a single non-lead step, e.g. --task bd-12 --plan builder")
    preflight(args)
    acquire_lock()
    try:
        for c in range(1, args.cycles + 1):
            cycle_id = f"{dt.datetime.now():%Y%m%d-%H%M}-c{c}"
            for step in plan:
                if STOP.exists():
                    print("STOP file found; stopping")
                    return 0
                status, text = run_step(step, cycle_id, args)
                waits = 0
                while status == "limited" and waits < args.max_limit_waits:
                    wait = limit_wait_seconds(text, args.limit_wait_min)
                    print(f"  plan usage limit; sleeping {wait // 60} min, then retrying {step}")
                    time.sleep(wait)
                    waits += 1
                    status, text = run_step(step, cycle_id, args, retry=True)
                if status == "limited":
                    print("  still limited after retries; stopping (the timer will start the next cycle)")
                    return 3
                if not args.dry_run:
                    time.sleep(args.pause)
        return 0
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
