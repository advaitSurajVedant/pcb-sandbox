#!/usr/bin/env python3
"""cycle: run the sandbox's roles unattended, one fresh headless Claude Code session per step.

Each step runs `claude -p <prompt> --agent <role> --output-format json` with a turn cap and a
list-price budget cap. Afterwards the driver undoes any commits the agent made (keeping their changes),
restores ignore rules, reverts every change outside the role's write area (logged to
registry/incidents.jsonl), appends token use to registry/tokens.jsonl, and commits the step. On a plan
usage limit it sleeps until the reset time it can parse (or --limit-wait-min) and retries the step.
Before each cycle, while a tools/gpu-run or tools/holdout job runs, no builder or referee task is ready and
program.md, eval/VERSION and comms/rfc/ are unchanged since the last cycle commit, it polls every 60 s for up
to --job-wait-min (logged as "job-wait <id> <minutes>"); --no-job-wait turns this off.

After the plan it checks the cycle's health (failed or capped steps, incidents, tools/selftest.py,
progress). If anything is wrong the supervisor role runs, writes comms/ops/, and decides: continue,
retry one step, or pause (exit code 4). Two mostly-failed cycles in a row pause regardless. Last, it
regenerates logbook/ (tools/runlog.py) and commits it.

usage: python3 tools/cycle.py [--cycles N] [--plan lead:PLAN,builder,referee,lead:REVIEW]
                              [--task BD-ID --plan <role>] [--dry-run] [--no-commit] [--allow-dirty]
                              [--no-supervise] [--supervise "<what went wrong>"]
                              [--job-wait-min 180] [--no-job-wait]
exit codes: 0 done or stopped (STOP file), 3 still at a usage limit, 4 paused (supervisor or breaker).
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
import stat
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
IGNORED_OK = ("runs/", ".venv/", "graphify-out/", ".beads/", "STOP", ".claude/settings.local.json",
              ".beads.gate.lock", ".claude/.cc-writes/", ".pytest_cache/")
IGNORED_OK_PARTS = ("__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache")
# The sandbox masks these with /dev/null mounts; a killed session leaves them on disk as empty files
# (comms/rfc/2026-10-07-ignore-sandbox-stubs.md). No agent wrote them, so delete them, not quarantine.
SANDBOX_STUBS = (".bash_profile", ".bashrc", ".profile", ".zshrc", ".zprofile", ".gitconfig", ".gitmodules",
                 ".idea", ".vscode", ".mcp.json", ".ripgreprc", ".claude/commands", ".claude/launch.json",
                 ".claude/loop.md", ".claude/output-styles", ".claude/routines", ".claude/scheduled_tasks.json",
                 ".claude/workflows")
EXCLUDE = ROOT / ".git/info/exclude"
SAVED = {}  # content of .git/info/exclude at start, restored after every step

STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "pcb"  # outside the repo
EVENTS = STATE / "events.jsonl"
HEALTH = ROOT / "runs/state/health-history.json"
VERDICT = ROOT / "comms/ops/verdict.json"
EVENTS_ON = [True]  # off for --dry-run

MAX_TURNS = {"lead": 60, "referee": 80, "builder": 60, "supervisor": 30}
BUDGET_USD = {"lead": 6, "referee": 8, "builder": 8, "supervisor": 3}  # list-price estimate cap, a runaway guard

# pcb 8.6: the strategy model. A plan step "lead:PLAN@<model>" runs the lead on that model (pcb picks Fable 5.2 when a
# decision is due: program.md, How we work (8.6)). Its list-price cap is the role's times STRATEGY_BUDGET_X; when that
# model can't run the step (its usage limit, a refusal, an error before any work), the step runs again at once on the
# role's own model, and pcb waits before it asks for the strategy model again (STATE/strategy-fallback.json).
STRATEGY_BUDGET_X = 2.5
STRATEGY_FALLBACK = os.environ.get("PCB_STRATEGY_FALLBACK") or "opus"
STRATEGY_PROMPT = ("STRATEGY ({why}). This step runs on {model_word}, the strongest model, because a decision is due: "
                   "follow the STRATEGY steps in your brief, then the PLAN steps. Cycle {cycle}.")
STRATEGY_FALLBACK_PROMPT = ("STRATEGY ({why}). The strategy model couldn't run this step ({reason}), so it runs on your "
                            "usual model; any partial changes are in the last commit (git show --stat HEAD). Follow the "
                            "STRATEGY steps in your brief, then the PLAN steps. Cycle {cycle}.")


def model_word(model):
    m = re.match(r"claude-([a-z]+)-(\d+)-(\d+)$", model or "")
    return f"{m.group(1).title()} {m.group(2)}.{m.group(3)}" if m else (model or "")


def strategy_failed(res, text, limited):
    """True when the model, not the work, stopped the step: a usage limit, a refusal, or an error before any real work
    (an unknown model, a Claude Code too old for it, an overloaded model)."""
    if limited:
        return True
    if re.search(r"refus", f"{res.get('subtype') or ''} {res.get('stop_reason') or ''}", re.I):
        return True
    return bool(res.get("is_error")) and (res.get("num_turns") or 0) <= 3


def strategy_reason(res, text, limited):
    if limited:
        return "its usage limit is reached"
    t = " ".join(str(text or "").split())
    m = re.search(r"not_found_error[^.]{0,80}|model[^.]{0,80}(?:not found|not available|does not exist|invalid|unknown)"
                  r"|refus\w*[^.]{0,60}|overloaded[^.]{0,40}|API Error[^.]{0,120}", t, re.I)
    return m.group(0)[:160].strip(' "') if m else f"{res.get('subtype') or 'an error'} after {res.get('num_turns') or 0} turns"


def strategy_backoff(model, reason, wait_s):
    try:
        STATE.mkdir(parents=True, exist_ok=True)
        (STATE / "strategy-fallback.json").write_text(json.dumps(
            {"ts": now(), "model": model, "reason": reason, "until": time.time() + max(3600, int(wait_s))}) + "\n")
    except OSError:
        pass
PROMPTS = {
    "lead:PLAN": "PLAN. Follow the PLAN steps in your brief. Cycle {cycle}.",
    "lead:REVIEW": "REVIEW. Follow the REVIEW steps in your brief. Cycle {cycle}.",
    "builder": ("Continue your in-progress task if you have one (bd list -s in_progress -l role:builder --json), "
                "else claim your top ready task (bd ready -l role:builder --claim --json), and complete it per your "
                "brief. If nothing is ready, write a one-line handoff saying so and stop. Cycle {cycle}."),
    "referee": ("Continue your in-progress task if you have one (bd list -s in_progress -l role:referee --json), "
                "else claim your top ready task (bd ready -l role:referee --claim --json), and complete it per your "
                "brief; if none, evaluate registry/pending.txt when your harness exists. Otherwise stop. "
                "Cycle {cycle}."),
    "supervisor": ("SUPERVISE cycle {cycle}. The driver found problems; they are listed in {health}. Follow your "
                   "brief: find the causes, fix what is yours to fix, write comms/ops/<date>-{cycle}.md and "
                   "comms/ops/verdict.json (with \"cycle\": \"{cycle}\"), then stop."),
}
TASK_PROMPT = "Do beads task {task} per your brief (bd show {task}). Cycle {cycle}."
RETRY_NOTE = ("Your previous attempt was cut off by a usage limit; its partial changes are in the last commit "
              "(git show --stat HEAD). Continue the same task. ")
LIMIT_RE = re.compile(r"hit your (?:\w+ )?limit|usage limit|session limit|weekly limit|rate.?limit", re.I)
RESET_RE = re.compile(r"resets?\s+(?:at\s+)?(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", re.I)
CYCLE_COMMIT_RE = r"^\[[0-9]{8}-[0-9]{6}-(c[0-9]+|s)\]"  # git --grep -E for "[<cycle>][<step>] ..." commits
WAKE_PATHS = ("program.md", "eval/VERSION", "comms/rfc/")  # human input that ends a job wait


def now():
    return dt.datetime.now().isoformat(timespec="seconds")


def event(kind, **fields):
    """Append to ~/.local/state/pcb/events.jsonl (outside the repo, so no agent can rewrite it)."""
    rec = {"ts": now(), "kind": kind, **fields}
    if not EVENTS_ON[0]:
        return rec
    try:
        STATE.mkdir(parents=True, exist_ok=True)
        with EVENTS.open("a") as fh:
            fh.write(json.dumps(rec) + "\n")
    except OSError:
        pass
    return rec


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


def sandbox_stub(path):
    """An empty regular file at a SANDBOX_STUBS path: a placeholder, not a write. Content means a real write."""
    if path not in SANDBOX_STUBS:
        return False
    try:
        st = (ROOT / path).lstat()
    except OSError:
        return False
    return stat.S_ISREG(st.st_mode) and st.st_size == 0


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


def ignored_snapshot():
    """{path: (mtime_ns, size)} for every git-ignored file outside IGNORED_OK (boards, checkpoints, caches).
    Git can't restore ignored files, so the driver compares snapshots taken before and after each step."""
    snap = {}
    for status, path, _ in porcelain(ignored=True):
        if status != "!!" or ignored_ok(path):
            continue
        top = ROOT / path.rstrip("/")
        files = [top] if not top.is_dir() or top.is_symlink() else \
            (Path(d) / f for d, _, fs in os.walk(top) for f in fs)
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            if ignored_ok(rel):
                continue
            try:
                st = f.lstat()
            except OSError:
                continue
            snap[rel] = (st.st_mtime_ns, st.st_size)
    return snap


def job_owner(path, t0):
    """(id, role) of a detached tools/gpu-run job that wrote path during the step started at t0, or None.
    The job's role must own path (so it isn't the step's role), the job must have started before path was
    last written, and it must have been live during the step (no exit_code yet, or one written since t0)."""
    try:
        written = (ROOT / path).lstat().st_mtime
    except OSError:
        return None
    for d in sorted((ROOT / "runs/jobs").glob("*/")):
        try:
            owner = (d / "role").read_text().strip()
            started = (d / "pid").stat().st_mtime
        except OSError:
            continue
        if not owner or not allowed(path, owner) or started >= written:
            continue
        exit_code = d / "exit_code"
        if exit_code.exists() and exit_code.stat().st_mtime < t0:
            continue
        return d.name, owner
    return None


def live_job():
    """Id of a detached tools/gpu-run or tools/holdout job that is still running (live pid, no exit_code), or None.
    tools/holdout keeps its job in its private state and writes only pid and exit_code under runs/jobs."""
    for d in sorted((ROOT / "runs/jobs").glob("*/")):
        try:
            pid = int((d / "pid").read_text().strip())
        except (OSError, ValueError):
            continue
        if pid <= 0 or (d / "exit_code").exists():
            continue
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            continue
        except PermissionError:
            pass  # alive, another user's process
        return d.name
    return None


def live_job_of(role):
    """True when a live runs/jobs/ job was started by this role (its role file)."""
    for d in sorted((ROOT / "runs/jobs").glob("*/")):
        try:
            if (d / "role").read_text().strip() != role or (d / "exit_code").exists():
                continue
            os.kill(int((d / "pid").read_text().strip()), 0)
        except PermissionError:
            return True
        except (OSError, ValueError, ProcessLookupError):
            continue
        return True
    return False


def idle_twice():
    """True when the last two cycles' builder and referee steps changed no files (HEALTH history)."""
    try:
        hist = json.loads(HEALTH.read_text())
    except (OSError, json.JSONDecodeError):
        return False
    return len(hist) >= 2 and all(h.get("progress", 1) == 0 for h in hist[-2:])


def nothing_ready(count_builder=True):
    """True when bd lists no ready builder or referee task and no builder task in_progress (referee in_progress
    beads don't count; builder ones neither when count_builder is False). Any bd failure counts as work ready, so the
    cycle runs."""
    for role in ("builder", "referee"):
        if role == "referee" and in_progress_beads("referee") and live_job_of("referee"):
            continue  # the referee works one scoring job at a time; its queue waits for that job
        try:
            p = subprocess.run(["bd", "ready", "-l", f"role:{role}", "--json"], cwd=ROOT, capture_output=True,
                               text=True, timeout=60)
            if p.returncode != 0 or json.loads(p.stdout or "null") != []:
                return False
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
            return False
    if count_builder and in_progress_beads("builder"):
        return False
    return True


def in_progress_beads(role):
    """Ids of the role's beads still in_progress, or [] if bd fails."""
    try:
        p = subprocess.run(["bd", "list", "--status", "in_progress", "-l", f"role:{role}", "--json"], cwd=ROOT,
                           capture_output=True, text=True, timeout=60)
        rows = json.loads(p.stdout or "null") if p.returncode == 0 else []
        return [b["id"] for b in rows or [] if isinstance(b, dict) and b.get("id")]
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError, TypeError):
        return []


def inputs_changed():
    """True when program.md, eval/VERSION or comms/rfc/ changed since the last cycle commit (or there is none)."""
    last = git("log", "-1", "--format=%H", "--extended-regexp", f"--grep={CYCLE_COMMIT_RE}").stdout.strip()
    if not last:
        return True
    return bool(git("diff", "--name-only", last, "--", *WAKE_PATHS).stdout.strip()
                or git("ls-files", "--others", "--exclude-standard", "--", *WAKE_PATHS).stdout.strip())


def job_wait(args):
    """While a gpu-run or holdout job is live, no builder or referee task is ready and no human input changed, poll every
    60 s for up to --job-wait-min instead of running a cycle that can only note the job is still running.
    Returns (job id, minutes waited), or None when it didn't wait."""
    job, t0 = None, time.time()
    deadline = t0 + args.job_wait_min * 60
    idle = idle_twice()
    while time.time() < deadline and not STOP.exists():
        cur = live_job()
        if not cur or (job and cur != job) or inputs_changed() or not nothing_ready(count_builder=not idle):
            break
        if not job:
            print(f"job {cur} is running and no task is ready; waiting up to {args.job_wait_min} min", flush=True)
        job = cur
        time.sleep(min(60, max(deadline - time.time(), 0)))
    return (job, round((time.time() - t0) / 60)) if job else None


def enforce(role, cycle_id, base, before, t0):
    """Revert anything the role changed outside its area. Returns the incident list."""
    incidents = restore_ignore_rules(base, role, cycle_id)
    after = ignored_snapshot()
    for path, sig in sorted(after.items()):  # new or changed ignored files: only these are this step's doing
        if before.get(path) == sig or allowed(path, role):
            continue
        incidents.append(log_incident(cycle_id, role, path, "!!", quarantine(path, cycle_id)))
    for path in sorted(before.keys() - after.keys()):
        if not allowed(path, role):
            incidents.append(log_incident(cycle_id, role, path, "!!", "deleted (git-ignored, so it can't be restored)"))
    for status, path, orig in porcelain():
        paths = [p for p in (path, orig) if p]
        bad = [p for p in paths if not allowed(p, role)]
        if not bad:
            continue
        for p in bad:
            if status == "??" and sandbox_stub(p):
                (ROOT / p).unlink()
                continue
            job = job_owner(p, t0)
            if job:  # a detached job's output, not this step's: keep it so the step commit carries it
                with (ROOT / "logbook/RUN_HISTORY.md").open("a") as fh:
                    fh.write(f"job-write {job[0]} {job[1]} {p}\n")
                continue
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


def run_step(step, cycle_id, args, retry=False, note="", **fields):
    step, _, model = step.partition("@")   # pcb 8.6: "lead:PLAN@<model>" runs this step on the strategy model
    role = step.partition(":")[0]
    if role not in OWN["roles"]:
        raise SystemExit(f"unknown role in plan: {role}")
    if args.task and role not in ("lead", "supervisor"):
        prompt = TASK_PROMPT.format(task=args.task, cycle=cycle_id)
    else:
        prompt = (PROMPTS.get(step) or PROMPTS[role]).format(cycle=cycle_id, **fields)
    if role == "lead" and not args.task and (model or fields.get("strategy_fallback")):
        why = os.environ.get("PCB_STRATEGY_WHY") or "a decision is due"
        prompt = (STRATEGY_PROMPT.format(why=why, model_word=model_word(model), cycle=cycle_id) if model else
                  STRATEGY_FALLBACK_PROMPT.format(why=why, reason=fields["strategy_fallback"], cycle=cycle_id))
    if retry:
        prompt = RETRY_NOTE + prompt
    if note:
        prompt = note + " " + prompt
    cmd = [CLAUDE, "-p", prompt, "--agent", role, "--output-format", "json",
           "--permission-mode", args.permission_mode,
           "--max-turns", str(MAX_TURNS.get(role, 40)), "--max-budget-usd", str(BUDGET_USD.get(role, 5))]
    if model:
        cmd[-1] = str(round(BUDGET_USD.get(role, 5) * STRATEGY_BUDGET_X, 2))
        cmd += ["--model", model, "--fallback-model", STRATEGY_FALLBACK]
    t0 = time.time()
    stderr, rc = "", 0
    base = git("rev-parse", "HEAD").stdout.strip()
    branch = git("symbolic-ref", "-q", "--short", "HEAD").stdout.strip()
    before = {} if args.dry_run else ignored_snapshot()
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
            git("update-ref", f"refs/agent/{cycle_id}/{step.replace(':', '-')}", "HEAD")  # keep agent hashes reachable
            git("reset", "-q", "--soft", base)
            incidents.append(log_incident(cycle_id, role, "(agent commits)", "", f"soft-reset to {base[:10]}"))
        incidents += enforce(role, cycle_id, base, before, t0)
    changed = len([p for _, p, _ in porcelain() if not p.startswith(DRIVER_FILES)])
    tot, by_model = token_totals(res)
    record = {"ts": now(), "cycle": cycle_id, "step": step, "role": role, "task": args.task,
              "session_id": res.get("session_id"), "subtype": res.get("subtype"),
              "is_error": bool(res.get("is_error")), "limited": limited, "retry": retry or bool(note),
              "turns": res.get("num_turns"), "wall_s": round(time.time() - t0, 1),
              "tokens": tot, "by_model": by_model, "cost_usd_list_price": res.get("total_cost_usd"),
              "files_changed": changed, "incidents": len(incidents), "dry_run": args.dry_run,
              "summary": str(res.get("result") or "")[:400], "model_asked": model or None,
              "strategy_why": (os.environ.get("PCB_STRATEGY_WHY") or None) if model or fields.get("strategy_fallback") else None,
              "strategy_fallback": fields.get("strategy_fallback")}
    jappend(TOKENS, record)
    if not args.no_commit and not args.dry_run:
        tag = "[limited]" if limited else ("[error]" if res.get("is_error") else "")
        commit(cycle_id, step, record["summary"], tag)
    print(f"[{cycle_id}] {step}: {res.get('subtype')} turns={res.get('num_turns')} "
          f"in={tot['input']} out={tot['output']} cache_read={tot['cache_read']} "
          f"files={changed} incidents={len(incidents)} | {record['summary'][:90]!r}", flush=True)
    status = "limited" if limited else "error" if res.get("is_error") else "ok"
    if model and status != "ok" and not args.dry_run and strategy_failed(res, text, limited):
        reason = strategy_reason(res, text, limited)
        strategy_backoff(model, reason, limit_wait_seconds(text, 720) if limited else 6 * 3600)
        event("strategy_fallback", cycle=cycle_id, step=step, model=model, reason=reason)
        print(f"  {model_word(model)} couldn't run {step} ({reason}); running it on the role's own model", flush=True)
        fields = {k: v for k, v in fields.items() if k != "strategy_fallback"}
        return run_step(step, cycle_id, args, retry=retry, note=note, strategy_fallback=reason, **fields)
    return status, text, record


def selftest_failure():
    """'' when tools/selftest.py passes, else its last lines. Catches broken hooks, guard or driver."""
    try:
        p = subprocess.run([sys.executable, "tools/selftest.py"], cwd=ROOT, capture_output=True, text=True,
                           timeout=900, env=dict(os.environ, PCB_IN_SELFTEST="1",
                                                 XDG_STATE_HOME=str(ROOT / "runs/state/selftest")))
    except subprocess.TimeoutExpired:
        return "tools/selftest.py timed out after 15 min"
    return "" if p.returncode == 0 else "\n".join((p.stdout + p.stderr).strip().splitlines()[-25:])


def doctor_fails():
    try:
        p = subprocess.run(["bash", "tools/doctor.sh"], cwd=ROOT, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired):
        return ["tools/doctor.sh didn't finish"]
    return [line.strip() for line in p.stdout.splitlines() if line.strip().startswith("FAIL")]


def assess(cycle_id, records, run_checks=True, commit_log=True):
    """What went wrong in this cycle, for the supervisor. Also keeps a short history for the breaker."""
    problems, near_cap = [], []
    for r in records:
        if r.get("limited"):
            continue
        if (r.get("turns") or 0) >= MAX_TURNS.get(r["role"], 40):
            near_cap.append(f"near-cap {r['step']} {r.get('turns')}")
        if r.get("is_error"):
            problems.append({"kind": "step_failed", "step": r["step"], "subtype": r.get("subtype"),
                             "detail": (r.get("summary") or "")[:600]})
        elif (r.get("turns") or 0) >= MAX_TURNS.get(r["role"], 40) and (
                r.get("subtype") != "success" or in_progress_beads(r["role"])):
            problems.append({"kind": "turn_cap", "step": r["step"], "turns": r.get("turns"),
                             "detail": "the step used all its turns; the task may be too big or stuck"})
    if near_cap and commit_log:  # uncommitted, the supervisor step's enforce() would revert it as an incident
        (ROOT / "logbook").mkdir(exist_ok=True)
        with (ROOT / "logbook/RUN_HISTORY.md").open("a") as fh:
            fh.write("".join(f"{line}\n" for line in near_cap))
        commit(cycle_id, "logbook", "; ".join(near_cap))
    incidents = sum(r.get("incidents", 0) for r in records)
    if incidents >= 3:
        problems.append({"kind": "incidents", "count": incidents,
                         "detail": "roles wrote outside their areas; see registry/incidents.jsonl"})
    if run_checks and not os.environ.get("PCB_IN_SELFTEST"):  # never recurse from inside the self-tests
        st = selftest_failure()
        if st:
            problems.append({"kind": "selftest_failed", "detail": st})
    try:
        hist = json.loads(HEALTH.read_text())
    except (OSError, json.JSONDecodeError):
        hist = []
    progress = sum(r.get("files_changed", 0) for r in records if r["role"] in ("builder", "referee"))
    if records and progress == 0 and hist and hist[-1].get("progress", 1) == 0:
        problems.append({"kind": "no_progress",
                         "detail": "builder and referee changed no files in two cycles in a row"})
    errors = sum(1 for r in records if r.get("is_error") and not r.get("limited"))
    breaker = bool(records) and errors >= max(2, len(records) - 1) and bool(hist) and hist[-1].get("errors", 0) >= 2
    HEALTH.parent.mkdir(parents=True, exist_ok=True)
    HEALTH.write_text(json.dumps((hist + [{"cycle": cycle_id, "errors": errors, "progress": progress}])[-20:]))
    return {"cycle": cycle_id, "problems": problems, "breaker": breaker,
            "steps": [{k: r.get(k) for k in ("step", "subtype", "is_error", "limited", "turns", "files_changed",
                                             "incidents", "summary")} for r in records]}


def supervise(cycle_id, health, args):
    """Run the supervisor step on a health report; return its verdict (never raises)."""
    health["doctor_fail"] = [] if args.dry_run or os.environ.get("PCB_IN_SELFTEST") else doctor_fails()
    path = ROOT / "runs/state" / f"health-{cycle_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(health, indent=1))
    verdict = {"action": "continue", "retry_step": "", "reason": "", "human": ""}
    try:
        status, _, rec = run_step("supervisor", cycle_id, args, health=path.relative_to(ROOT).as_posix())
    except Exception as exc:  # the supervisor must never take the driver down
        status, rec = "error", {"summary": f"{exc.__class__.__name__}: {exc}"}
    try:
        v = json.loads(VERDICT.read_text())
        if v.get("cycle") == cycle_id and v.get("action") in ("continue", "retry", "pause"):
            verdict.update({k: str(v.get(k) or "") for k in verdict})
        else:
            verdict["reason"] = "no verdict for this cycle in comms/ops/verdict.json; continuing"
    except (OSError, json.JSONDecodeError):
        verdict["reason"] = "the supervisor left no readable verdict; continuing"
    if status == "error":
        verdict["reason"] = f"the supervisor step failed ({(rec.get('summary') or '')[:120]}); {verdict['reason']}"
    if health.get("breaker"):
        verdict.update(action="pause", reason="most steps failed in two cycles in a row (circuit breaker); "
                       + verdict["reason"],
                       human=verdict["human"] or "read logbook/FAILURES.md and comms/ops/, fix the cause, then pcb start")
    head = git("log", "-1", "--format=%s").stdout.strip()
    if head.startswith(f"[{cycle_id}][supervisor]"):  # name the commit after the decision, not the last chat line
        git("commit", "-q", "--amend", "-m",
            f"[{cycle_id}][supervisor] verdict: {verdict['action']}: {verdict['reason'][:90]}")
    event("supervisor", cycle=cycle_id, problems=[p["kind"] for p in health["problems"]], **verdict)
    print(f"[{cycle_id}] supervisor verdict: {verdict['action']} | {verdict['reason'][:120]}", flush=True)
    return verdict


def write_logbook(cycle_id, args):
    """Regenerate logbook/ from the records and commit it."""
    if args.dry_run or args.no_commit:
        return
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("pcb_runlog", ROOT / "tools/runlog.py")
        runlog = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runlog)
        runlog.generate(ROOT, EVENTS)
    except Exception as exc:  # the logbook must never take the driver down
        print(f"  logbook not updated: {exc.__class__.__name__}: {exc}", file=sys.stderr)
    commit(cycle_id, "logbook", "run history and failures updated")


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
    ap.add_argument("--no-supervise", action="store_true", help="skip the health check and supervisor step")
    ap.add_argument("--supervise", metavar="PROBLEM", help="only run the supervisor on this problem text")
    ap.add_argument("--job-wait-min", type=int, default=180,
                    help="max minutes to wait before a cycle while a gpu-run or holdout job runs and no task is ready")
    ap.add_argument("--no-job-wait", action="store_true", help="never wait for a running gpu-run or holdout job")
    args = ap.parse_args(argv)
    plan = [s.strip() for s in args.plan.split(",") if s.strip()]
    if args.task and (len(plan) != 1 or plan[0].startswith("lead")):
        raise SystemExit("--task needs a single non-lead step, e.g. --task bd-12 --plan builder")
    EVENTS_ON[0] = not args.dry_run
    preflight(args)
    acquire_lock()
    try:
        if args.supervise:
            cycle_id = f"{dt.datetime.now():%Y%m%d-%H%M%S}-s"
            health = {"cycle": cycle_id, "breaker": False, "steps": [],
                      "problems": [{"kind": "driver_error", "detail": args.supervise[-3000:]}]}
            verdict = supervise(cycle_id, health, args)
            write_logbook(cycle_id, args)
            return 4 if verdict["action"] == "pause" else 0
        for c in range(1, args.cycles + 1):
            waited = None if args.dry_run or args.no_job_wait else job_wait(args)
            cycle_id = f"{dt.datetime.now():%Y%m%d-%H%M%S}-c{c}"
            event("cycle_start", cycle=cycle_id, plan=plan)
            if waited:
                event("job_wait", cycle=cycle_id, job=waited[0], minutes=waited[1])
                if not args.no_commit:  # uncommitted, the first step's enforce() would revert it as an incident
                    with (ROOT / "logbook/RUN_HISTORY.md").open("a") as fh:
                        fh.write(f"job-wait {waited[0]} {waited[1]}\n")
                    commit(cycle_id, "logbook", f"job-wait {waited[0]} {waited[1]}")
            records, outcome = [], 0
            for step in plan:
                if STOP.exists():
                    print("STOP file found; stopping", flush=True)
                    outcome = -1
                    break
                status, text, rec = run_step(step, cycle_id, args)
                waits = 0
                while status == "limited" and waits < args.max_limit_waits:
                    wait = limit_wait_seconds(text, args.limit_wait_min)
                    print(f"  plan usage limit; sleeping {wait // 60} min, then retrying {step}", flush=True)
                    event("limit_wait", cycle=cycle_id, step=step, minutes=wait // 60)
                    time.sleep(wait)
                    waits += 1
                    status, text, rec = run_step(step, cycle_id, args, retry=True)
                records.append(rec)
                if status == "limited":
                    print("  still limited after retries; stopping (the next run continues)", flush=True)
                    outcome = 3
                    break
                if not args.dry_run:
                    time.sleep(args.pause)
            if outcome == 0 and not args.dry_run and not args.no_supervise:
                health = assess(cycle_id, records, commit_log=not args.no_commit)
                if health["problems"] or health["breaker"]:
                    verdict = supervise(cycle_id, health, args)
                    step = verdict.get("retry_step", "")
                    if verdict["action"] == "retry" and step in [s.partition("@")[0] for s in plan] and step != "supervisor":
                        note = (f"Your previous attempt in this cycle failed; the supervisor's report is in comms/ops/ "
                                f"(cycle {cycle_id}): {verdict['reason']}.")
                        _, _, rec = run_step(step, cycle_id, args, note=note)
                        records.append(rec)
                    if verdict["action"] == "pause":
                        outcome = 4
            ok = sum(1 for r in records if not r.get("is_error"))
            event("cycle_end", cycle=cycle_id, steps=len(records), ok=ok, failed=len(records) - ok,
                  outcome={0: "done", -1: "stopped", 3: "usage limit", 4: "paused"}[outcome])
            write_logbook(cycle_id, args)
            if outcome:
                return max(outcome, 0)
        return 0
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
