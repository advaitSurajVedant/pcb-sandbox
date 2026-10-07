#!/usr/bin/env python3
"""pb: playbook manager. Playbooks are procedural memory: short procedures written from verified runs.

Lifecycle: playbooks/_inbox/<name>.md (draft, any role) -> promote -> playbooks/active/<name>.md
(lead) -> retire -> playbooks/archive/<name>.md. Each bullet has an id and helpful/harmful counters,
"- [<name>-3] (+2/-0) text". Agents vote on bullets they relied on; the lead edits bullets in place
instead of rewriting whole playbooks (whole rewrites caused "context collapse" in ACE, arXiv 2510.04618).

usage:
  tools/pb.py list [--all|--inbox|--active|--archive] [--role ROLE]
  tools/pb.py index [--role ROLE] [--max N]          (printed by the SessionStart hook)
  tools/pb.py show <name>
  tools/pb.py new <name> --desc "<when to use>" [--roles a,b] [--task ID]
  tools/pb.py next-id <name>
  tools/pb.py vote <bullet-id> up|down
  tools/pb.py used <name> ok|fail
  tools/pb.py promote <name> [--force]
  tools/pb.py retire <name>
  tools/pb.py lint [<name>]
"""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PB = ROOT / "playbooks"
LOCS = {"inbox": PB / "_inbox", "active": PB / "active", "archive": PB / "archive"}
STATS = PB / "stats.json"
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{2,48}$")
BULLET = re.compile(r"^(\s*- \[)([a-z0-9-]+-\d+)(\] \(\+)(\d+)(/-)(\d+)(\).*)$")
REQUIRED = ("## When to use", "## Steps", "## Verify")
MAX_LINES, MAX_DESC, MAX_ACTIVE = 80, 200, 40

TEMPLATE = """---
name: {name}
description: {desc}
roles: [{roles}]
created: {date}
verified_by: [{task}]
---
## When to use
- [{name}-1] (+0/-0) <the situation this solves; when NOT to use it>

## Steps
- [{name}-2] (+0/-0) <exact command or script call that worked; prefer one script over many steps>

## Verify
- [{name}-3] (+0/-0) <command that proves it worked, and the expected output>

## Pitfalls
- [{name}-4] (+0/-0) <what went wrong on the way and the fix>
"""


def today():
    return dt.date.today().isoformat()


def load_stats():
    return json.loads(STATS.read_text()) if STATS.exists() else {}


def save(path: Path, text: str):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def save_stats(stats):
    STATS.parent.mkdir(parents=True, exist_ok=True)
    save(STATS, json.dumps(stats, indent=1, sort_keys=True) + "\n")


def find(name):
    for loc, folder in LOCS.items():
        p = folder / f"{name}.md"
        if p.exists():
            return loc, p
    return None, None


def meta_of(path: Path):
    text = path.read_text()
    meta = {}
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        for line in text[4:end].splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                v = v.strip()
                if v.startswith("[") and v.endswith("]"):
                    v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
                meta[k.strip()] = v
    return meta, text


def counters(text):
    plus = minus = 0
    for line in text.splitlines():
        m = BULLET.match(line)
        if m:
            plus += int(m.group(4))
            minus += int(m.group(6))
    return plus, minus


def all_playbooks(locs=("active", "inbox")):
    stats = load_stats()
    rows = []
    for loc in locs:
        for p in sorted(LOCS[loc].glob("*.md")):
            meta, text = meta_of(p)
            s = stats.get(p.stem, {})
            plus, minus = counters(text)
            rows.append({"name": p.stem, "loc": loc, "desc": meta.get("description", ""),
                         "roles": meta.get("roles", ["all"]), "ok": s.get("ok", 0), "fail": s.get("fail", 0),
                         "uses": s.get("uses", 0), "plus": plus, "minus": minus,
                         "score": s.get("ok", 0) - 2 * s.get("fail", 0) + (plus - minus) / 2})
    return rows


def for_role(row, role):
    roles = row["roles"] if isinstance(row["roles"], list) else [row["roles"]]
    return role is None or "all" in roles or role in roles


def index_lines(role=None, max_n=25):
    rows = [r for r in all_playbooks() if for_role(r, role)]
    active = sorted((r for r in rows if r["loc"] == "active"), key=lambda r: -r["score"])
    drafts = sorted((r for r in rows if r["loc"] == "inbox"), key=lambda r: -r["score"])[:5]
    out = [f"- {r['name']} [{r['ok']} ok/{r['fail']} fail]: {r['desc']}" for r in active[:max_n]]
    out += [f"- {r['name']} (draft, unproven): {r['desc']}" for r in drafts]
    hidden = len(active) - max_n
    if hidden > 0:
        out.append(f"... {hidden} more: tools/pb.py list --role {role or ''}".rstrip())
    return out


def lint_one(path: Path, strict=False):
    errs = []
    meta, text = meta_of(path)
    if meta.get("name") != path.stem:
        errs.append(f"frontmatter name {meta.get('name')!r} != file name {path.stem!r}")
    desc = meta.get("description", "")
    if not desc or desc.startswith("<"):
        errs.append("missing description")
    elif len(desc) > MAX_DESC:
        errs.append(f"description longer than {MAX_DESC} chars")
    if "roles" not in meta:
        errs.append("missing roles")
    for sec in REQUIRED:
        if sec not in text:
            errs.append(f"missing section '{sec}'")
    if len(text.splitlines()) > MAX_LINES:
        errs.append(f"longer than {MAX_LINES} lines: split it or move steps into a script")
    ids = [m.group(2) for m in map(BULLET.match, text.splitlines()) if m]
    if len(ids) != len(set(ids)):
        errs.append("duplicate bullet ids")
    bad = [i for i in ids if not i.startswith(path.stem + "-")]
    if bad:
        errs.append(f"bullet ids must start with '{path.stem}-': {bad[:3]}")
    if strict and re.search(r"\(\+\d+/-\d+\) <", text):
        errs.append("template placeholders left (lines starting with '<')")
    return errs


def cmd_list(args):
    locs = ("active", "inbox")
    if "--all" in args:
        locs = ("active", "inbox", "archive")
    for flag in ("--inbox", "--active", "--archive"):
        if flag in args:
            locs = (flag[2:],)
    role = args[args.index("--role") + 1] if "--role" in args else None
    rows = [r for r in all_playbooks(locs) if for_role(r, role)]
    if not rows:
        print("(no playbooks)")
    for r in rows:
        print(f"{r['loc']:<7} {r['name']:<30} {r['ok']} ok/{r['fail']} fail  +{r['plus']}/-{r['minus']}  {r['desc'][:90]}")
    return 0


def cmd_new(args):
    if not args or not NAME.match(args[0]):
        print("name must match [a-z0-9][a-z0-9-]{2,48}", file=sys.stderr)
        return 64
    name = args[0]
    if find(name)[0]:
        print(f"{name} exists ({find(name)[0]}); add bullets to it instead", file=sys.stderr)
        return 65
    opt = lambda k, d="": args[args.index(k) + 1] if k in args else d  # noqa: E731
    desc = opt("--desc")
    if not desc or len(desc) > MAX_DESC:
        print(f"--desc is required (<= {MAX_DESC} chars): when should an agent use this?", file=sys.stderr)
        return 64
    roles = ", ".join(x.strip() for x in opt("--roles", "all").split(","))
    path = LOCS["inbox"] / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    save(path, TEMPLATE.format(name=name, desc=desc, roles=roles, date=today(), task=opt("--task")))
    stats = load_stats()
    stats.setdefault(name, {"uses": 0, "ok": 0, "fail": 0, "created": today(), "last_used": None})
    save_stats(stats)
    print(f"created {path.relative_to(ROOT)}: fill the sections, then: tools/pb.py lint {name}")
    return 0


def cmd_next_id(args):
    loc, path = find(args[0]) if args else (None, None)
    if not path:
        print("no such playbook", file=sys.stderr)
        return 1
    nums = [int(m.group(2).rsplit("-", 1)[1]) for m in map(BULLET.match, path.read_text().splitlines()) if m]
    print(f"{args[0]}-{max(nums, default=0) + 1}")
    return 0


def cmd_vote(args):
    if len(args) != 2 or args[1] not in ("up", "down"):
        print("usage: tools/pb.py vote <bullet-id> up|down", file=sys.stderr)
        return 64
    bid, way = args
    name = bid.rsplit("-", 1)[0]
    loc, path = find(name)
    if not path:
        print(f"no playbook for bullet {bid}", file=sys.stderr)
        return 1
    out, hit = [], False
    for line in path.read_text().splitlines():
        m = BULLET.match(line)
        if m and m.group(2) == bid:
            plus, minus = int(m.group(4)) + (way == "up"), int(m.group(6)) + (way == "down")
            line = f"{m.group(1)}{bid}{m.group(3)}{plus}{m.group(5)}{minus}{m.group(7)}"
            hit = True
        out.append(line)
    if not hit:
        print(f"bullet {bid} not found in {path.relative_to(ROOT)}", file=sys.stderr)
        return 1
    save(path, "\n".join(out) + "\n")
    print(f"{bid}: voted {way}")
    return 0


def cmd_used(args):
    if len(args) != 2 or args[1] not in ("ok", "fail") or not find(args[0])[0]:
        print("usage: tools/pb.py used <existing-name> ok|fail", file=sys.stderr)
        return 64
    stats = load_stats()
    s = stats.setdefault(args[0], {"uses": 0, "ok": 0, "fail": 0, "created": None, "last_used": None})
    s["uses"] += 1
    s[args[1]] += 1
    s["last_used"] = today()
    save_stats(stats)
    print(f"{args[0]}: {s['ok']} ok / {s['fail']} fail")
    return 0


def cmd_promote(args):
    if not args:
        return 64
    name, force = args[0], "--force" in args
    loc, path = find(name)
    if loc != "inbox":
        print(f"{name} is not in the inbox (found: {loc})", file=sys.stderr)
        return 1
    errs = lint_one(path, strict=True)
    if errs:
        print("fix first: " + "; ".join(errs), file=sys.stderr)
        return 1
    if load_stats().get(name, {}).get("ok", 0) < 1 and not force:
        print(f"{name} has no successful reuse yet (tools/pb.py used {name} ok); use --force to override", file=sys.stderr)
        return 1
    if len(list(LOCS["active"].glob("*.md"))) >= MAX_ACTIVE:
        print(f"warning: {MAX_ACTIVE}+ active playbooks; merge or retire some", file=sys.stderr)
    LOCS["active"].mkdir(parents=True, exist_ok=True)
    os.replace(path, LOCS["active"] / path.name)
    print(f"promoted {name}")
    return 0


def cmd_retire(args):
    loc, path = find(args[0]) if args else (None, None)
    if loc not in ("active", "inbox"):
        print("no such active or draft playbook", file=sys.stderr)
        return 1
    LOCS["archive"].mkdir(parents=True, exist_ok=True)
    os.replace(path, LOCS["archive"] / path.name)
    print(f"retired {args[0]}")
    return 0


def cmd_lint(args):
    paths = [find(args[0])[1]] if args else [p for loc in ("inbox", "active") for p in sorted(LOCS[loc].glob("*.md"))]
    if args and paths[0] is None:
        print("no such playbook", file=sys.stderr)
        return 1
    bad = 0
    for p in paths:
        errs = lint_one(p)
        if errs:
            bad += 1
            print(f"{p.relative_to(ROOT)}: " + "; ".join(errs))
    active = len(list(LOCS["active"].glob("*.md")))
    if active > MAX_ACTIVE:
        print(f"warning: {active} active playbooks (> {MAX_ACTIVE}); merge or retire")
    print(f"lint: {len(paths) - bad}/{len(paths)} ok")
    return 1 if bad else 0


def cmd_show(args):
    loc, path = find(args[0]) if args else (None, None)
    if not path:
        print("no such playbook", file=sys.stderr)
        return 1
    print(path.read_text(), end="")
    return 0


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    cmd, args = argv[1], argv[2:]
    if cmd == "index":
        role = args[args.index("--role") + 1] if "--role" in args else None
        n = int(args[args.index("--max") + 1]) if "--max" in args else 25
        print("\n".join(index_lines(role, n)) or "(no playbooks)")
        return 0
    handlers = {"list": cmd_list, "new": cmd_new, "next-id": cmd_next_id, "vote": cmd_vote, "used": cmd_used,
                "promote": cmd_promote, "retire": cmd_retire, "lint": cmd_lint, "show": cmd_show}
    if cmd not in handlers:
        print(f"unknown command {cmd!r}; see tools/pb.py --help", file=sys.stderr)
        return 64
    return handlers[cmd](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
