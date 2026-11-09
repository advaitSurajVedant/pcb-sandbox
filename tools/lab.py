#!/usr/bin/env python3
"""The lab's records (pcb 8.0; pcb 8.6: the strategy model: lab.py think): the owner's directives, the experiments, and each version's map.

    python3 tools/lab.py brief                       read this first at every PLAN step (about 40 lines)
    python3 tools/lab.py directive list [--all] | show D3
    python3 tools/lab.py directive read D3 --reading "..." --plan "..." [--exp E5]   lead: your reading and plan
                                                                          (--exp: open experiments that carry it out)
    python3 tools/lab.py directive ask D3 --question "..."                 lead: one question when it is unclear
    python3 tools/lab.py directive done D3 --result "..."                  lead: fulfilled (the owner closes it)
    python3 tools/lab.py exp similar "<the idea in a sentence>"            anyone: what was tried before
    python3 tools/lab.py exp new --title T --lever L --hypothesis H --change C --check K --budget N
                                 --target "<cause: boards>" [--directive D3] [--line L] [--why-new W] [--bugfix B]   lead
                                 (--target, 8.1: the failure it attacks, from tools/autopsy.py summary)
    python3 tools/lab.py exp list [--all] | show E5
    python3 tools/lab.py exp step E5 --note "what this step does"        builder, at the start of each step on it
    python3 tools/lab.py exp verdict E5 --verdict gain|no-gain|broken|inconclusive --result R --lesson L
                                 [--diagnosis runs/autopsy/<run>/<suite>/summary.json]   referee (or lead)
    python3 tools/lab.py exp stop E5 --lesson "..."                      lead
    python3 tools/lab.py exp budget E5 --add 2 --why "..."               lead
    python3 tools/lab.py exp card E5 --task-desc ... --inputs ... --label ... --data ... --metric ... --baseline-name ...
                                 --baseline 0.77 --train 0.91 --heldout 0.48 [--failure "why it fell short"]
                                                                          8.1: a learned model's card (builder, referee)
    python3 tools/lab.py version add <line>-v<N> --parent <id> --exp E5 --summary "..."
                                 (--stages stages.json | --like <id>) [--set stage.param=value ...]   builder
    python3 tools/lab.py version add <line>-v<N> --backfill [--replace] --stages s.json   the map of a past version
                                                                          (builder or referee)
    python3 tools/lab.py version stages <id>          its stages as JSON, to copy and edit for the next version
    python3 tools/lab.py version show <id> | diff <id> [--vs <id>] | list [--line L]
    python3 tools/lab.py check                        validate every record
    python3 tools/lab.py think "<why>"                lead: ask for a strategy step (pcb 8.6: the lead's next step
                                                      runs on Fable 5.2, at most 3 a day)

The records are JSON files under lab/ (git-tracked; the driver commits them with each step). Only this tool writes
them: never edit them by hand. Directives come only from the owner (pcb adds them from pcb tell and the dashboard).
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import sys
from pathlib import Path

ROOT = Path(os.environ.get("LAB_ROOT") or Path(__file__).resolve().parents[1])
LAB = ROOT / "lab"
ROLE = os.environ.get("PCB_ROLE", "")
CYCLE = os.environ.get("PCB_CYCLE", "")

LEVERS = {
    "core": "our own router, plan first (8.5): find the bundles, plan their paths, layers and via rows, lay them; Freerouting for the single wires",
    "learn": "a learned model on the GPU",
    "finish": "finishing and repair after routing",
    "group": "which wires travel together, and in what order",
    "place": "placement",
    "fr-wrapper": "the Freerouting step and its settings (frozen but for its time: bug fixes only)",
    "time": "the time a board gets and how the router spends it (the time plan, 8.2): scale with the board, stop on no progress",
    "layers": "bundles, layers and vias (the via plan, 8.4): which signals run together on one layer, where vias go, planes kept",
    "scorer": "scoring (frozen unless the owner asks)",
    "data": "data and test boards",
    "infra": "tools, speed and plumbing",
    "diagnose": "finding out what fails and why (traces, autopsies, model cards): doesn't count against the 3",
}
NEEDS_TARGET = ("core", "learn", "finish", "group", "place", "fr-wrapper", "time", "layers")   # 8.1: they say which failure they attack
STAGE_KINDS = {
    "input": "read the board and its rules", "plan": "decide what goes where (groups, order, corridors)",
    "route": "our own routing search", "external": "an outside tool (Freerouting)", "learn": "a learned model decides",
    "repair": "fix what is broken (rip-up, re-route, repair loop)", "check": "a check inside the router",
    "finish": "finishing touches and output"}
VERDICTS = ("gain", "no-gain", "broken", "inconclusive")
D_OPEN = ("new", "asking", "planned", "active", "done")
E_OPEN = ("planned", "running", "scoring")
MAX_RUNNING = 3
SIM_REFUSE = 0.5       # an idea this close to a past one needs --why-new
SIM_SHOW = 0.22
SUITES = re.compile(r"^(dev|place|smoke|e|p|c|r|aa)$")
VER_RX = re.compile(r"\b([a-z][a-z0-9]*(?:-[a-z][a-z0-9]*)*?)(?:@|-|_)v(\d+)(?![\d.])")


# ------------------------------------------------------------------ plumbing
def die(msg, code=2):
    print(f"lab: {msg}", file=sys.stderr)
    sys.exit(code)


def now():
    return dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def builder_tagged():
    """Experiment ids ("E398") named as [E<n>] in the title of a role:builder bead that is not closed, or None if bd
    fails (then every experiment counts as having builder work)."""
    import subprocess
    try:
        p = subprocess.run(["bd", "list", "-l", "role:builder", "-n", "0", "--json"], cwd=ROOT, capture_output=True, text=True,
                           timeout=60)
        rows = json.loads(p.stdout or "null") if p.returncode == 0 else None
        if not isinstance(rows, list):
            return None
        return {m for b in rows if isinstance(b, dict) and b.get("status") != "closed"
                for m in re.findall(r"\[(E\d+)\]", str(b.get("title") or ""))}
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return None


def day(ts):
    return str(ts or "")[5:10]


def one_line(s, n=None):
    s = " ".join(str(s or "").split())
    return s if not n or len(s) <= n else s[: n - 1].rstrip() + "…"


def need(*roles):
    """Agents may only do their own role's part; the owner (no role: pcb, a person at a terminal) may do anything."""
    if ROLE and ROLE not in roles:
        die(f"only the {' or '.join(roles)} does this (you are the {ROLE})")


def owner_only(what):
    if ROLE:
        die(f"only the owner {what} (pcb does it from pcb tell and the dashboard); agents write their own ideas "
            f"as experiments: lab.py exp new")


def folder(kind):
    return LAB / kind


def path_of(kind, rid):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,80}", rid or ""):
        die(f"bad id {rid!r}")
    return folder(kind) / f"{rid}.json"


def load(kind, rid, must=True):
    p = path_of(kind, rid)
    if not p.exists():
        if must:
            die(f"no {kind[:-1]} {rid} (lab.py {'exp' if kind == 'experiments' else kind[:-1]} list)")
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        die(f"{p.relative_to(ROOT)} isn't valid JSON ({e}); it was edited by hand?")


def load_all(kind):
    out = []
    d = folder(kind)
    if not d.is_dir():
        return out
    for p in sorted(d.glob("*.json")):
        try:
            r = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(r, dict) and r.get("id"):
            out.append(r)
    return out


def save(kind, rec):
    p = path_of(kind, rec["id"])
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def next_id(kind, prefix):
    n = 0
    for r in load_all(kind):
        m = re.fullmatch(prefix + r"(\d+)", str(r.get("id")))
        if m:
            n = max(n, int(m.group(1)))
    return f"{prefix}{n + 1:03d}"


def note(rec, what, by=None):
    rec.setdefault("history", []).append({"when": now(), "by": by or ROLE or "owner", "cycle": CYCLE, "what": one_line(what, 300)})


def norm_vid(v):
    """fr-keepout@v21 and fr-keepout-v21 are the same version: the id is <line>-v<N>."""
    v = str(v or "").strip().lower().replace("@", "-")
    m = VER_RX.fullmatch(v)
    return (f"{m.group(1)}-v{int(m.group(2))}", m.group(1), int(m.group(2))) if m else (v, "", None)


# ------------------------------------------------------------------ similarity: has this been tried before?
STOP = set("""a an the and or of to in on for with by at from as is are be been this that these those it its into than
then we our new try trying tried use using used add adds added more less make makes so not no only also each every
when where which while all any one two per via than very much most should would will can could may might same just
its their there here what how why who out over under about after before again first last next""".split())
SYN = [(r"\btime[ -]?(?:caps?|limits?|outs?|budgets?)\b|\btimeouts?\b|\blonger time\b", " timecap "),
       (r"\brip[ -]?ups?\b", " ripup "), (r"\bpost[ -_]?retr(?:y|ies)\b", " postretry "),
       (r"\bretr(?:y|ies|ied|ying)\b|\bre-?runs?\b|\bagain\b", " retry "),
       (r"\bfree[ -]?routing\b|\bfr\b", " freerouting "), (r"\bkeep[ -]?outs?\b", " keepout "),
       (r"\bneural (?:net|network)s?\b|\bnetworks?\b|\bnn\b|\bmodels?\b", " net "),
       (r"\bover[ -]?hangs?\b", " overhang "), (r"\bwindows?\b", " window "), (r"\ba\*|\bastar\b", " astar "),
       (r"\bvias?\b", " via "), (r"\bboards?\b", " board "), (r"\bwires?\b|\btraces?\b|\btracks?\b", " wire ")]


def stem(w):
    for suf in ("ings", "ing", "ers", "er", "ies", "ied", "es", "ed", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf in ("ies", "ied") else "")
    return w


def terms(text):
    t = " " + str(text or "").lower() + " "
    for rx, rep in SYN:
        t = re.sub(rx, rep, t)
    return [stem(w) for w in re.findall(r"[a-z][a-z0-9*]+", t) if w not in STOP and len(w) > 1]


def exp_text(e):
    return " ".join(str(e.get(k) or "") for k in ("title", "hypothesis", "change")) + f" lever{e.get('lever') or ''}"


def similar(text, lever=None, exclude=None, exps=None):
    """[(score, experiment)] most similar first: tf-idf cosine over the experiments' words, the same lever counting a
    little extra. Numbers don't count: the same idea with another number is the same idea."""
    exps = [e for e in (exps if exps is not None else load_all("experiments")) if e.get("id") != exclude]
    docs = [terms(exp_text(e)) for e in exps]
    q = terms(text + (f" lever{lever}" if lever else ""))
    if not q or not docs:
        return []
    df = {}
    for d in docs:
        for w in set(d):
            df[w] = df.get(w, 0) + 1
    n = len(docs)

    def vec(ws):
        tf = {}
        for w in ws:
            tf[w] = tf.get(w, 0) + 1
        return {w: c * (math.log((n + 1) / (df.get(w, 0) + 1)) + 1) for w, c in tf.items()}

    qv = vec(q)
    qn = math.sqrt(sum(x * x for x in qv.values())) or 1
    out = []
    for e, d in zip(exps, docs):
        dv = vec(d)
        dn = math.sqrt(sum(x * x for x in dv.values())) or 1
        s = sum(qv[w] * dv.get(w, 0) for w in qv) / (qn * dn)
        if lever and e.get("lever") == lever:
            s = min(1.0, s + 0.05)
        out.append((round(s, 2), e))
    out.sort(key=lambda x: -x[0])
    return out


def show_similar(hits, limit=4):
    for s, e in hits[:limit]:
        if s < SIM_SHOW:
            break
        v = e.get("verdict") or e.get("status")
        print(f"  {e['id']} ({s:.2f}) [{e.get('lever')}] {one_line(e.get('title'), 70)}: {v}"
              + (f"; lesson: {one_line(e.get('lesson'), 90)}" if e.get("lesson") else ""))


# ------------------------------------------------------------------ directives
def d_status(d):
    st = d.get("status") or "new"
    if st in ("planned", "active"):
        exps = [load("experiments", x, must=False) for x in d.get("experiments") or []]
        st = "active" if any(e and e.get("status") in ("running", "scoring") for e in exps) else "planned"
    return st


def cmd_directive(a):
    if a.op == "list":
        ds = load_all("directives")
        if not a.all:
            ds = [d for d in ds if d.get("status") in D_OPEN]
        for d in ds:
            print(f"{d['id']} {d_status(d):8} {day(d.get('when'))}  {one_line(d.get('text'), 100)}")
        if not ds:
            print("no open directives" if not a.all else "no directives yet")
        return
    if a.op == "add":
        owner_only("adds directives")
        text = one_line(a.text, 4000)
        if not text:
            die("the directive is empty")
        for d in load_all("directives"):   # the same message twice (a retry) is one directive
            if one_line(d.get("text")) == text and str(d.get("when", ""))[:16] == str(a.when or "")[:16]:
                print(d["id"])
                return
        d = {"id": next_id("directives", "D"), "text": text, "when": a.when or now(), "source": a.source or "pcb tell",
             "status": "new", "reading": "", "plan": "", "question": "", "experiments": [], "result": "",
             "owner_note": one_line(a.note, 600)}
        note(d, f"from the owner ({d['source']})", by="owner")
        save("directives", d)
        print(d["id"])
        return
    d = load("directives", a.id)
    if a.op == "show":
        print(json.dumps({**d, "status": d_status(d)}, indent=1, ensure_ascii=False))
        return
    if a.op == "read":
        need("lead")
        if not (a.reading or "").strip() or not (a.plan or "").strip():
            die("give both --reading (what the owner asked, in your words, without narrowing it) and --plan (what "
                "you do about it, and the first step, which runs this cycle or the next)")
        for x in [s.strip() for s in (a.exp or "").split(",") if s.strip()]:   # an open experiment that carries it out
            e = load("experiments", x)
            if e.get("status") not in E_OPEN:
                die(f"{x} is {e.get('status')}: link an open experiment, or start a new one")
            if x not in d.setdefault("experiments", []):
                d["experiments"].append(x)
            e.setdefault("directives", [])
            if d["id"] not in e["directives"] and e.get("directive") != d["id"]:
                e["directives"].append(d["id"])
                note(e, f"also carries out {d['id']}")
                save("experiments", e)
        d.update(reading=one_line(a.reading, 1200), plan=one_line(a.plan, 1200), question="", status="planned")
        note(d, "read: " + d["plan"])
        save("directives", d)
        print(f"{d['id']} {d_status(d)}: {one_line(d['plan'], 120)}")
        if not d.get("experiments"):
            print("next: lab.py exp new --directive " + d["id"] + " ... (unless the plan needs no experiment, e.g. "
                  "it asked a question you answered in the reading; then lab.py directive done)")
        return
    if a.op == "ask":
        need("lead")
        q = one_line(a.question, 600)
        if not q:
            die("--question is empty")
        d.update(question=q, status="asking")
        note(d, "asked the owner: " + q)
        save("directives", d)
        print(f"{d['id']} asking: {q}")
        return
    if a.op == "done":
        need("lead")
        if not (a.result or "").strip():
            die("--result: what came of it, with the evidence (a verdict, a version, numbers)")
        d.update(result=one_line(a.result, 1200), status="done")
        note(d, "done: " + d["result"])
        save("directives", d)
        print(f"{d['id']} done; the owner closes it or reopens it")
        return
    if a.op in ("close", "reopen", "answer"):
        owner_only(f"{a.op}s a directive")
        txt = one_line(a.text, 2000)
        if a.op == "close":
            d.update(status="closed", owner_note=txt or d.get("owner_note", ""))
            note(d, "closed by the owner" + (": " + txt if txt else ""), by="owner")
        elif a.op == "reopen":
            d.update(status="new", owner_note=txt, result="")
            note(d, "reopened by the owner" + (": " + txt if txt else ""), by="owner")
        else:
            d.update(status="new", owner_note=txt)
            note(d, "the owner answered: " + txt, by="owner")
        save("directives", d)
        print(f"{d['id']} {d['status']}")
        return
    die(f"unknown directive op {a.op}")


# ------------------------------------------------------------------ experiments
def e_line(e):
    used, bud = len(e.get("steps") or []), e.get("budget") or 0
    return (f"{e['id']} [{e.get('lever')}] {one_line(e.get('title'), 64)}  steps {used}/{bud}"
            + (f"  {e.get('directive')}" if e.get("directive") else "") + f"  {e.get('status')}"
            + (f"  versions: {', '.join(e.get('versions') or [])}" if e.get("versions") else "")
            + (f"  tasks: {', '.join(e.get('tasks') or [])}" if e.get("tasks") else ""))


def cmd_exp(a):
    if a.op == "similar":
        hits = similar(a.text, a.lever)
        if not hits or hits[0][0] < SIM_SHOW:
            print("nothing close was tried before")
        else:
            print("tried before (similarity in brackets; 1 = the same words):")
            show_similar(hits, 6)
        return
    if a.op == "list":
        es = load_all("experiments")
        if not a.all:
            es = [e for e in es if e.get("status") in E_OPEN]
        for e in es:
            print(e_line(e))
        if not es:
            print("no experiments running" if not a.all else "no experiments yet")
        return
    if a.op == "new":
        need("lead")
        miss = [k for k in ("title", "lever", "hypothesis", "change", "check") if not (getattr(a, k) or "").strip()]
        if miss or not a.budget:
            die("give --title, --lever, --hypothesis, --change, --check and --budget (missing: "
                + ", ".join(miss + ([] if a.budget else ["budget"])) + ")")
        if a.lever not in LEVERS:
            die("--lever is one of: " + ", ".join(f"{k} ({v})" for k, v in LEVERS.items()))
        if a.lever == "fr-wrapper" and not (a.bugfix or "").strip():
            die("the Freerouting step is frozen (program.md, How we work): its settings (retries, passes, windows, "
                "trims) get bug fixes only. Give --bugfix \"<what is broken, with the evidence>\" if it is one. Not frozen: "
                "its time (the time plan, 8.2: --lever time) and its via cost, preferred directions and which layers carry "
                "signals (the via plan, 8.4: --lever layers). Otherwise put the effort into the plan-first core (8.5) or the learning bet.")
        if a.budget > 6 and not (a.why_budget or "").strip():
            die("more than 6 builder steps needs --why-budget \"...\" (split it into experiments with their own checks "
                "if you can)")
        if a.lever in NEEDS_TARGET and not (a.target or "").strip():
            die("--target: the cause and the boards this attacks, from the autopsy (tools/autopsy.py summary), e.g. "
                "\"via: 52 opens on 120-channel, 50 on PSLab\" or \"free: 363 on Aleste (time cap)\". Every experiment "
                "names the failure it means to shrink; its verdict reports how that failure changed.")
        running = [e for e in load_all("experiments") if e.get("status") in E_OPEN and e.get("lever") != "diagnose"
                   and e.get("by") != "owner"]   # the owner's plans start theirs beside the lead's three
        if any(e.get("status") == "scoring" for e in running):   # only waiting for the Referee, no builder step: free
            tagged = builder_tagged()
            if tagged is not None:
                running = [e for e in running if e.get("status") != "scoring" or e["id"] in tagged]
        if a.lever != "diagnose" and len(running) >= MAX_RUNNING and ROLE:   # the owner's own (pcb's plans) start now
            die(f"{len(running)} experiments are open already ({', '.join(e['id'] for e in running)}); at most "
                f"{MAX_RUNNING} at once: finish or stop one first (lab.py exp stop)")
        hits = similar(f"{a.title} {a.hypothesis} {a.change}", a.lever)
        close = [(s, e) for s, e in hits if s >= SIM_REFUSE]
        if close and not (a.why_new or "").strip():
            print("refused: this is close to what was tried before:", file=sys.stderr)
            for s, e in close[:4]:
                print(f"  {e['id']} ({s:.2f}) {one_line(e.get('title'), 80)}: {e.get('verdict') or e.get('status')}"
                      + (f"; lesson: {one_line(e.get('lesson'), 100)}" if e.get("lesson") else ""), file=sys.stderr)
            die("if it really differs, say how with --why-new \"<what is different this time and why it could work "
                "now>\"; else pick another idea", 3)
        if a.directive:
            d = load("directives", a.directive)
            if d.get("status") == "closed":
                die(f"{a.directive} is closed")
        e = {"id": next_id("experiments", "E"), "title": one_line(a.title, 160), "directive": a.directive or "",
             "line": a.line or "", "lever": a.lever, "hypothesis": one_line(a.hypothesis, 800),
             "change": one_line(a.change, 800), "check": one_line(a.check, 800), "budget": int(a.budget),
             "why_budget": one_line(a.why_budget, 300), "why_new": one_line(a.why_new, 600),
             "bugfix": one_line(a.bugfix, 600), "steps": [], "status": "planned", "versions": [], "verdict": "",
             "result": "", "lesson": "", "created": now(), "by": ROLE or "owner", "cycle": CYCLE,
             "similar": [{"id": x["id"], "score": s} for s, x in hits[:3] if s >= SIM_SHOW],
             "tasks": [t.strip() for t in (a.task or "").split(",") if t.strip()],
             "target": one_line(a.target, 600)}
        note(e, "created")
        save("experiments", e)
        if a.directive:
            d = load("directives", a.directive)
            d.setdefault("experiments", []).append(e["id"])   # its status stays: a new one still needs the lead's reading
            note(d, f"experiment {e['id']}: {e['title']}")
            save("directives", d)
        print(e["id"])
        if e["similar"]:
            print("related (not refused):")
            show_similar(hits, 3)
        return
    e = load("experiments", a.id)
    if a.op == "show":
        print(json.dumps(e, indent=1, ensure_ascii=False))
        return
    if a.op == "step":
        need("builder")
        if e.get("status") not in E_OPEN:
            die(f"{e['id']} is {e.get('status')}; the lead reopens it or starts a new one")
        e.setdefault("steps", []).append({"when": now(), "cycle": CYCLE, "by": ROLE or "owner",
                                          "note": one_line(a.note, 300)})
        if e.get("status") == "planned":
            e["status"] = "running"
        save("experiments", e)
        used, bud = len(e["steps"]), e.get("budget") or 0
        print(f"{e['id']} step {used} of {bud}: {one_line(e.get('title'), 80)}")
        if used > bud:
            print(f"over budget ({used} of {bud}): finish this step, write in your handoff what is left, and let the "
                  "lead decide (lab.py exp budget or exp stop)")
        print(f"check: {e.get('check')}")
        return
    if a.op == "verdict":
        need("referee", "lead")
        if a.verdict not in VERDICTS:
            die("--verdict is one of " + ", ".join(VERDICTS))
        if not (a.result or "").strip() or not (a.lesson or "").strip():
            die("give --result (the numbers, against what) and --lesson (one line: what we learned)")
        e.update(verdict=a.verdict, result=one_line(a.result, 800), lesson=one_line(a.lesson, 400), status="done",
                 ended=now())
        if a.diagnosis:   # 8.1: the autopsy of the version's run, so the verdict shows which failures moved
            try:
                sm = json.loads(Path(a.diagnosis).read_text())
                e["diagnosis"] = {"run": sm.get("run"), "suite": sm.get("suite"), "totals": sm.get("totals"),
                                  "opens": sm.get("opens"), "unclean": sm.get("unclean"),
                                  "boards": {x["board"]: {"opens": x.get("opens"), "classes": x.get("classes")}
                                             for x in sm.get("boards") or [] if x.get("opens")}}
            except (OSError, ValueError, KeyError, TypeError) as ex:
                die(f"--diagnosis {a.diagnosis}: {ex} (it is runs/autopsy/<run>/<suite>/summary.json)")
        elif e.get("lever") in NEEDS_TARGET and e.get("lever") != "learn":
            print("note: no --diagnosis given; run tools/autopsy.py on the version's run and pass its summary.json, so "
                  "the owner sees which failures moved", file=sys.stderr)
        if a.version:
            vid = norm_vid(a.version)[0]
            if vid not in e.get("versions", []):
                e.setdefault("versions", []).append(vid)
        note(e, f"verdict {a.verdict}: {e['result']}")
        save("experiments", e)
        print(f"{e['id']} {a.verdict}")
        return
    if a.op == "stop":
        need("lead")
        if not (a.lesson or "").strip():
            die("--lesson: one line, what we learned (or why it stops)")
        e.update(status="stopped", lesson=one_line(a.lesson, 400), ended=now(), verdict=e.get("verdict") or "inconclusive")
        note(e, "stopped: " + e["lesson"])
        save("experiments", e)
        print(f"{e['id']} stopped")
        return
    if a.op == "card":   # 8.1: what a learned model does, from what, and how it compares with a plain baseline
        need("builder", "referee", "lead")
        card = dict(e.get("card") or {})
        for k, attr in (("task", "task_desc"), ("inputs", "inputs"), ("label", "label"), ("data", "data"),
                        ("metric", "metric"), ("baseline_name", "baseline_name"), ("why_failed", "failure")):
            v = getattr(a, attr, "")
            if (v or "").strip():
                card[k] = one_line(v, 400)
        for k, attr in (("baseline", "baseline"), ("train", "train"), ("heldout", "heldout")):
            v = getattr(a, attr, "")
            if (v or "").strip():
                try:
                    card[k] = float(v)
                except ValueError:
                    die(f"--{attr} is a number (the metric's value)")
        if not card:
            die("give the card's fields: --task-desc (what it predicts, from what), --inputs, --label, --data (boards, "
                "samples, how they are split), --metric, --baseline-name and --baseline (a plain rule's score), --train "
                "and --heldout (the model's score), --failure (why it fell short, when it did)")
        e["card"] = card
        note(e, "model card: " + ", ".join(sorted(card)))
        save("experiments", e)
        print(f"{e['id']} card: " + json.dumps(card))
        return
    if a.op == "budget":
        need("lead")
        if not a.add or not (a.why or "").strip():
            die("give --add N and --why \"...\"")
        e["budget"] = int(e.get("budget") or 0) + int(a.add)
        if e.get("status") == "done":
            die(f"{e['id']} has its verdict; start a new experiment instead")
        note(e, f"budget +{a.add}: {a.why}")
        save("experiments", e)
        print(f"{e['id']} budget {e['budget']}")
        return
    die(f"unknown exp op {a.op}")


# ------------------------------------------------------------------ versions and their maps
def check_stages(stages):
    if not isinstance(stages, list) or not stages:
        die("stages: a JSON list of stages, in the order they run")
    if len(stages) > 24:
        die("at most 24 stages; group small steps into one")
    ids = set()
    out = []
    for i, s in enumerate(stages):
        if not isinstance(s, dict):
            die(f"stage {i + 1} isn't an object")
        sid = str(s.get("id") or "")
        if not re.fullmatch(r"[a-z][a-z0-9_-]{0,30}", sid):
            die(f"stage {i + 1}: id {sid!r} must be a short slug (a-z, 0-9, - or _)")
        if sid in ids:
            die(f"stage id {sid} twice")
        ids.add(sid)
        if not str(s.get("label") or "").strip():
            die(f"stage {sid}: a label in plain words")
        if s.get("kind") not in STAGE_KINDS:
            die(f"stage {sid}: kind is one of " + ", ".join(STAGE_KINDS))
        st = {"id": sid, "label": one_line(s["label"], 60), "kind": s["kind"]}
        if s.get("does"):
            st["does"] = one_line(s["does"], 240)
        params = s.get("params") or {}
        if not isinstance(params, dict):
            die(f"stage {sid}: params is an object")
        if params:
            st["params"] = {str(k)[:40]: (v if isinstance(v, (int, float, bool)) or v is None else one_line(v, 80))
                            for k, v in list(params.items())[:16]}
        loop = s.get("loop")
        if loop:
            if not isinstance(loop, dict) or not str(loop.get("until") or "").strip():
                die(f"stage {sid}: loop is {{\"back_to\": \"<an earlier stage id, or this one>\", \"over\": \"...\", "
                    f"\"until\": \"...\", \"max\": N}}")
            bt = str(loop.get("back_to") or sid)
            if bt not in ids:
                die(f"stage {sid}: loop back_to {bt!r} must be this stage or an earlier one")
            st["loop"] = {"back_to": bt, "over": one_line(loop.get("over"), 40), "until": one_line(loop["until"], 100)}
            if loop.get("max") is not None:
                st["loop"]["max"] = loop["max"]
        if s.get("optional"):
            st["optional"] = True
        if s.get("when"):
            st["when"] = one_line(s["when"], 100)
        out.append(st)
    return out


def diff_stages(old, new):
    P = {s["id"]: s for s in old or []}
    C = {s["id"]: s for s in new or []}
    out = {"added": [s for s in C if s not in P], "removed": [s for s in P if s not in C], "changed": {}}
    for sid, b in C.items():
        if sid not in P:
            continue
        a, ch = P[sid], {}
        for k in ("label", "kind", "optional", "when", "does"):
            if a.get(k) != b.get(k):
                ch[k] = [a.get(k), b.get(k)]
        pa, pb = a.get("params") or {}, b.get("params") or {}
        pd = {k: [pa.get(k), pb.get(k)] for k in sorted(set(pa) | set(pb)) if pa.get(k) != pb.get(k)}
        if pd:
            ch["params"] = pd
        if (a.get("loop") or None) != (b.get("loop") or None):
            ch["loop"] = [a.get("loop"), b.get("loop")]
        if ch:
            out["changed"][sid] = ch
    if [s for s in P if s in C] != [s for s in C if s in P]:
        out["reordered"] = True
    return out


def diff_text(d):
    if d is None:
        return ["(its parent has no map, so there is no stage diff)"]
    lines = [f"+ {s}" for s in d.get("added", [])] + [f"- {s}" for s in d.get("removed", [])]
    for sid, ch in d.get("changed", {}).items():
        parts = []
        for k, (x, y) in (ch.get("params") or {}).items():
            parts.append(f"{k} {x}→{y}")
        for k in ("label", "kind", "optional", "when", "does", "loop"):
            if k in ch:
                parts.append(f"{k} changed")
        lines.append(f"~ {sid}: " + ", ".join(parts))
    if d.get("reordered"):
        lines.append("~ the stages run in another order")
    return lines or ["the same stages and settings as its parent (the change is inside a stage's code)"]


def param_repeats(vid, d):
    """Earlier versions that changed the same settings of the same stages without a gain."""
    if not d or d.get("added") or d.get("removed") or not d.get("changed"):
        return []
    keys = {(sid, k) for sid, ch in d["changed"].items() for k in (ch.get("params") or {})}
    if not keys or any(set(ch) - {"params"} for ch in d["changed"].values()):
        return []
    exps = {e["id"]: e for e in load_all("experiments")}
    out = []
    for v in load_all("versions"):
        if v["id"] == vid or not v.get("diff"):
            continue
        vk = {(sid, k) for sid, ch in (v["diff"].get("changed") or {}).items() for k in (ch.get("params") or {})}
        if keys & vk:
            e = exps.get(v.get("experiment") or "")
            verdict = (e or {}).get("verdict") or v.get("verdict_before_v8") or ""
            if verdict in ("no-gain", "broken", "no"):
                out.append(v["id"])
    return out


def parse_set(items, stages):
    stages = json.loads(json.dumps(stages))
    by = {s["id"]: s for s in stages}
    for it in items or []:
        m = re.fullmatch(r"([a-z][a-z0-9_-]*)\.([A-Za-z0-9_.-]+)=(.*)", it)
        if not m or m.group(1) not in by:
            die(f"--set {it!r}: stage.param=value with a stage of the map ({', '.join(by)})")
        raw = m.group(3)
        try:
            val = json.loads(raw)
        except ValueError:
            val = raw
        by[m.group(1)].setdefault("params", {})[m.group(2)] = val
    return stages


def cmd_version(a):
    if a.op == "list":
        vs = load_all("versions")
        if a.line:
            vs = [v for v in vs if v.get("line") == a.line]
        vs.sort(key=lambda v: (v.get("line") or "", v.get("v") or 0))
        for v in vs:
            print(f"{v['id']:24} parent {v.get('parent') or '-':22} {v.get('experiment') or '':5} "
                  f"{'map' if v.get('stages') else 'no map'}  {one_line(v.get('summary'), 70)}")
        if not vs:
            print("no versions recorded yet")
        return
    vid, line, num = norm_vid(a.id)
    if a.op == "add":
        need("builder", "referee") if a.backfill else need("builder")   # the Referee may map the past versions
        if num is None:
            die("the id is <line>-v<N>, e.g. bundle-core-v2 or fr-keepout-v47")
        old = load("versions", vid, must=False)
        if old and not a.replace:
            die(f"{vid} is recorded already (--replace corrects its map)")
        parent = None
        if a.parent:
            pid = norm_vid(a.parent)[0]
            parent = load("versions", pid, must=False)
            if not parent and not a.backfill:
                die(f"no version {pid} (lab.py version list); register the parent first, or --backfill")
        elif not a.backfill and not a.first:
            die("--parent <id>: the version this one changes (--first for the first version of a new line)")
        if not a.backfill:
            if not a.exp:
                die("--exp E<n>: the experiment this version belongs to")
            e = load("experiments", a.exp)
            if e.get("status") not in E_OPEN:
                die(f"{a.exp} is {e.get('status')}")
        if a.stages:
            try:
                stages = json.loads(Path(a.stages).read_text(encoding="utf-8"))
            except (OSError, ValueError) as ex:
                die(f"--stages {a.stages}: {ex}")
            if isinstance(stages, dict):
                stages = stages.get("stages")
        elif a.like:
            src = load("versions", norm_vid(a.like)[0])
            stages = src.get("stages") or []
            if not stages:
                die(f"{src['id']} has no map to copy; give --stages")
        else:
            die("--stages <file.json> (the whole pipeline, in order) or --like <id> (the same as that version's)")
        stages = check_stages(parse_set(a.set, check_stages(stages)))
        if not (a.summary or "").strip():
            if old and old.get("summary") and a.backfill:
                a.summary = old["summary"]
            else:
                die("--summary: one plain line, what this version does differently")
        v = dict(old or {})   # --replace: what the import knew (run cards, settings, the old verdict) stays
        v.update({"id": vid, "line": line, "v": num,
                  "parent": parent["id"] if parent else (norm_vid(a.parent)[0] if a.parent else (old or {}).get("parent", "")),
                  "experiment": a.exp or (old or {}).get("experiment", ""), "summary": one_line(a.summary, 300),
                  "stages": stages, "commit": a.commit or (old or {}).get("commit", ""),
                  "registered": (old or {}).get("registered") or now(), "mapped": now(), "by": ROLE or "owner",
                  "cycle": CYCLE, "backfilled": bool(a.backfill)})
        v["diff"] = diff_stages(parent.get("stages"), stages) if parent and parent.get("stages") else None
        rep = param_repeats(vid, v["diff"])
        if rep:
            v["repeat_of"] = rep
        save("versions", v)
        if a.exp and not a.backfill:
            e = load("experiments", a.exp)
            if vid not in e.get("versions", []):
                e.setdefault("versions", []).append(vid)
            e["status"] = "scoring"
            note(e, f"version {vid} registered")
            save("experiments", e)
        print(f"{vid} recorded" + (f" (changes against {v['parent']}):" if v["parent"] else ""))
        if v["parent"]:
            for ln in diff_text(v["diff"]):
                print("  " + ln)
        if rep:
            print(f"warning: only settings changed, and earlier versions changed the same settings without a gain: "
                  f"{', '.join(rep)}. Say in your handoff why this time differs.")
        return
    v = load("versions", vid)
    if a.op == "show":
        print(json.dumps(v, indent=1, ensure_ascii=False))
        return
    if a.op == "stages":
        print(json.dumps(v.get("stages") or [], indent=1, ensure_ascii=False))
        return
    if a.op == "diff":
        other = load("versions", norm_vid(a.vs)[0]) if a.vs else (load("versions", v["parent"], must=False) if v.get("parent") else None)
        if not other:
            die(f"{vid} has no parent on record; --vs <id>")
        d = diff_stages(other.get("stages"), v.get("stages")) if other.get("stages") and v.get("stages") else None
        print(f"{vid} against {other['id']}:")
        for ln in diff_text(d):
            print("  " + ln)
        ca, cb = other.get("config") or {}, v.get("config") or {}
        cd = [f"{k}: {ca.get(k)}→{cb.get(k)}" for k in sorted(set(ca) | set(cb)) if ca.get(k) != cb.get(k)]
        if cd:
            print("  settings in the run cards: " + "; ".join(cd[:12]))
        return
    die(f"unknown version op {a.op}")


# ------------------------------------------------------------------ the brief
def budget_line():
    p = ROOT / "runs/state/budget.json"
    try:
        b = json.loads(p.read_text())
    except (OSError, ValueError):
        return ""
    if not b.get("budget"):
        return f"Today's spend: ${b.get('spent', 0):.0f} (no daily budget set)."
    return (f"Today's spend: ${b.get('spent', 0):.0f} of ${b['budget']:.0f} (pcb budget; the run waits for tomorrow "
            f"when it's used up, so keep steps lean).")


def cmd_brief(a):
    ds = load_all("directives")
    es = load_all("experiments")
    vs = {v["id"]: v for v in load_all("versions")}
    print(f"LAB BRIEF {now()[:16].replace('T', ' ')}  (tools/lab.py brief; records in lab/)")
    print()
    opened = [d for d in ds if d.get("status") in D_OPEN]
    order = {"new": 0, "asking": 1, "done": 3}
    opened.sort(key=lambda d: (order.get(d_status(d), 2), d["id"]))
    print("THE OWNER'S DIRECTIVES (answer every NEW one in this PLAN: lab.py directive read; never park or narrow them)")
    if not opened:
        print("  none open")
    for d in opened:
        st = d_status(d)
        label = {"new": "NEW", "asking": "ASKED", "planned": "planned", "active": "active",
                 "done": "done, the owner closes it"}.get(st, st)
        print(f"  {d['id']} {label:10} {day(d.get('when'))} \"{one_line(d.get('text'), 150)}\"")
        if d.get("owner_note") and st == "new":
            print(f"       the owner added: {one_line(d['owner_note'], 150)}")
        if st == "new" and d.get("experiments"):
            print("       already carried out by: " + ", ".join(
                f"{x} ({next((e.get('status') for e in es if e['id'] == x), '?')})" for x in d["experiments"])
                + "; link it in your reading (--exp)")
        if st == "asking":
            print(f"       you asked: {one_line(d.get('question'), 120)} (waiting for the answer)")
        elif d.get("plan"):
            exps = ", ".join(f"{x} {next((e.get('status') for e in es if e['id'] == x), '?')}" for x in d.get("experiments") or [])
            print(f"       plan: {one_line(d['plan'], 130)}" + (f" [{exps}]" if exps else " [no experiment yet]"))
    print()
    for line in strategy_lines():
        print(line)
    print()
    run = [e for e in es if e.get("status") in E_OPEN]
    counted = [e for e in run if e.get("lever") != "diagnose" and e.get("by") != "owner"]
    owners = [e for e in run if e.get("lever") != "diagnose" and e.get("by") == "owner"]
    print(f"OPEN EXPERIMENTS ({len(counted)} of at most {MAX_RUNNING}"
          + (f", plus {len(owners)} from the owner's plans" if owners else "")
          + (f", plus {len(run) - len(counted) - len(owners)} finding out what fails" if len(run) > len(counted) + len(owners) else "") + ")")
    if not run:
        print("  none: start the main bet and the learning bet (program.md, Direction)")
    for e in run:
        used, bud = len(e.get("steps") or []), e.get("budget") or 0
        flag = "  OVER BUDGET" if used > bud else ""
        print(f"  {e['id']} [{e.get('lever')}] {one_line(e.get('title'), 70)}  steps {used}/{bud}{flag}  {e.get('status')}"
              + (f"  ({e['directive']})" if e.get("directive") else ""))
        if e.get("target"):
            print(f"       target: {one_line(e['target'], 120)}")
        for vid in e.get("versions") or []:
            print(f"       version {vid}" + (" (waiting for the Referee)" if e.get("status") == "scoring" else ""))
    print()
    done = sorted([e for e in es if e.get("status") in ("done", "stopped") and not e.get("imported")],
                  key=lambda e: e.get("ended") or e.get("created") or "")[-6:]
    if done:
        print("LATEST VERDICTS")
        for e in reversed(done):
            print(f"  {e['id']} {e.get('verdict') or e.get('status')}: {one_line(e.get('title'), 60)}"
                  + (f"; {one_line(e.get('result'), 80)}" if e.get("result") else "")
                  + (f" Lesson: {one_line(e.get('lesson'), 100)}" if e.get("lesson") else ""))
        print()
    waiting = [v for v in vs.values() if v.get("experiment") and not v.get("backfilled")
               and next((e for e in es if e["id"] == v["experiment"] and e.get("status") == "scoring"), None)]
    if waiting:
        print("FOR THE REFEREE: " + ", ".join(v["id"] for v in waiting))
        print()
    # what keeps not working
    by_lever = {}
    for e in sorted(es, key=lambda e: e.get("ended") or e.get("created") or ""):
        if e.get("status") in ("done", "stopped"):
            by_lever.setdefault(e.get("lever"), []).append(e.get("verdict"))
    streaks = []
    for lv, vds in by_lever.items():
        n = 0
        for x in reversed(vds):
            if x == "gain":
                break
            n += 1
        if n >= 3:
            streaks.append(f"{lv}: {n} in a row without a gain")
    if streaks:
        print("REPEAT WATCH: " + "; ".join(streaks) + ". Don't spend more there without a new idea.")
        print()
    diag = diagnosis_lines()
    if diag:
        print()
        for ln in diag:
            print(ln)
    bl = budget_line()
    if bl:
        print(bl)


def diagnosis_lines():
    """8.1: where the champion's open connections come from, by cause (tools/autopsy.py's newest summary of it)."""
    idx_p = ROOT / "runs/autopsy/index.json"
    try:
        idx = json.loads(idx_p.read_text())
    except (OSError, ValueError):
        return ["WHERE IT FAILS: no autopsy yet (pcb runs one on the champion; or: uv run python tools/autopsy.py run "
                "runs/eval/<run>/<suite>)"]
    champ = ""
    try:
        cj = json.loads((ROOT / "scoreboard/champions.json").read_text())
        suites = sorted((cj.get("suites") or {}).items(), reverse=True,
                        key=lambda kv: (str(kv[0]).startswith("dev"), str(kv[1].get("since") or "") if isinstance(kv[1], dict) else "", str(kv[0])))
        for _s, c in suites:   # the routing suite's champion: the newest dev suite's (dev-v2-rs2 over dev-v2-rs), else any
            m = re.match(r"([a-z0-9-]+?)[@-]v(\d+)", str(c.get("champion") or "")) if isinstance(c, dict) else None
            if m:
                champ = f"{m.group(1)}@v{m.group(2)}"
                break
    except (OSError, ValueError):
        pass
    cand = [x for x in idx if champ and str(x.get("run", "")).startswith(champ + "-")] or idx
    if not cand:
        return []
    x = max(cand, key=lambda x: x.get("made") or "")
    try:
        s = json.loads((ROOT / "runs/autopsy" / x["path"]).read_text())
    except (OSError, ValueError, KeyError):
        return []
    t = s.get("totals") or {}
    words = {"free": "a free path existed (the router stopped)", "via": "needed a via that fits (layer assignment)",
             "wires": "blocked by other nets' wires (order, rip-up)", "walled": "walled in by pads or edge (pours, necking)"}
    out = [f"WHERE IT FAILS: {s.get('run')} on {s.get('suite')}: {s.get('opens')} open connections on "
           f"{s.get('unclean')} unclean boards (tools/autopsy.py summary for more)"]
    for k in ("free", "via", "wires", "walled"):
        if t.get(k):
            out.append(f"  {t[k]:5} {words[k]}")
    for bb in sorted([y for y in s.get("boards") or [] if y.get("opens")], key=lambda y: -y["opens"])[:6]:
        v = bb.get("vias") or {}
        out.append(f"  {bb['board'][:34]:34} {bb['opens']:4} open: " + ", ".join(f"{k} {n}" for k, n in (bb.get("classes") or {}).items() if n)
                   + f"; vias {v.get('ours')} vs designer {v.get('designer', '?')}")
    vp = s.get("via_plan") or {}
    if vp.get("boards"):
        out.append(f"  bundles and vias (8.4): {vp.get('order_test')} connections can run side by side on one layer by the order "
                   f"test; we kept {vp.get('ours_one_layer')} so, the designers {vp.get('designer_one_layer')}; vias on nets one "
                   f"layer could carry: ours {vp.get('needless_vias')}, the designers' {vp.get('designer_needless_vias')}")
    bt = vp.get("bundles") or {}
    if bt.get("bundles"):
        out.append(f"  bundles (8.5: adjacent pins to adjacent pins): {bt.get('bundles')} bundle{'' if bt.get('bundles') == 1 else 's'} of {bt.get('wires')} wires; the "
                   f"designers keep {bt.get('designer_mm')} mm of them side by side, we keep {bt.get('kept_mm')} mm (bundle score "
                   f"{bt.get('score')}); their vias in rows: ours {bt.get('ours_vias_grouped')} of {bt.get('ours_vias')}, the "
                   f"designers' {bt.get('designer_vias_grouped')} of {bt.get('designer_vias')}")
    out.append("  Name the cause and boards you attack (--target); judge by how that cause moves.")
    return out


# ------------------------------------------------------------------ check, and history from before 8.0
def cmd_check(a):
    probs = []
    ids = {k: {r["id"]: r for r in load_all(k)} for k in ("directives", "experiments", "versions")}
    for d in ids["directives"].values():
        if d.get("status") not in D_OPEN + ("closed",):
            probs.append(f"{d['id']}: status {d.get('status')!r}")
        for x in d.get("experiments") or []:
            if x not in ids["experiments"]:
                probs.append(f"{d['id']}: experiment {x} doesn't exist")
    for e in ids["experiments"].values():
        if e.get("lever") not in LEVERS:
            probs.append(f"{e['id']}: lever {e.get('lever')!r}")
        if e.get("status") not in E_OPEN + ("done", "stopped"):
            probs.append(f"{e['id']}: status {e.get('status')!r}")
        if e.get("directive") and e["directive"] not in ids["directives"]:
            probs.append(f"{e['id']}: directive {e['directive']} doesn't exist")
    for v in ids["versions"].values():
        if v.get("stages"):
            try:
                check_stages(v["stages"])
            except SystemExit:
                probs.append(f"{v['id']}: its map doesn't check")
        if v.get("experiment") and v["experiment"] not in ids["experiments"]:
            probs.append(f"{v['id']}: experiment {v['experiment']} doesn't exist")
    run = [e for e in ids["experiments"].values() if e.get("status") in E_OPEN and e.get("lever") != "diagnose"
           and e.get("by") != "owner"]   # the owner's plans start theirs beside the lead's three
    if len(run) > MAX_RUNNING:
        probs.append(f"{len(run)} experiments open (at most {MAX_RUNNING})")
    for p in probs:
        print(p)
    print(f"{sum(len(v) for v in ids.values())} records, {len(probs)} problems")
    sys.exit(1 if probs else 0)


LEVER_GUESS = [("finish", r"repair|finish|teardrop|pull[- ]?tight|drc ?fix|cleanup|clean-up"),
               ("place", r"\bplac|anneal|legaliz|courtyard|joint[- ]search"),
               ("learn", r"\bnet\b|neural|model|torch|train|learn|predict|gpu|value"),
               ("core", r"bundle[- ]core|corridor|ribbon|a\*|astar|pathfinder|maze|own[- ]router"),
               ("group", r"group|bundl"),
               ("fr-wrapper", r"freerouting|time ?cap|timeout|retr|keep-?out|window|passes|overhang|trim|optimi[sz]"),
               ("scorer", r"scor|evaluat|metric|release"),
               ("data", r"suite|dataset|manifest|boards? set")]
LINE_LEVER = {"fr-keepout": "fr-wrapper", "placement": "place", "joint-search": "place", "predictor": "learn",
              "grouping-model": "group", "own-router": "core", "bundle-core": "core"}


def guess_lever(line, text):
    """The kind of change a version from before 8.0 made: its line's own kind when its words fit it, else the first
    kind its words fit, else its line's."""
    t = str(text or "").lower()
    hits = [lv for lv, rx in LEVER_GUESS if re.search(rx, t)]
    if LINE_LEVER.get(line) in hits:
        return LINE_LEVER[line]
    hits = [lv for lv in hits if lv != "fr-wrapper" or LINE_LEVER.get(line) in (None, "fr-wrapper")]
    return hits[0] if hits else LINE_LEVER.get(line, "infra")


def vids_in(*vals):
    for val in vals:
        for m in VER_RX.finditer(str(val or "").lower()):
            line = re.sub(r"^(?:(?:builder|referee|lead|supervisor|run|runs|eval|candidate|cand|exp|registry|routers?)-)+",
                          "", m.group(1))
            if not line or SUITES.match(line) or line.endswith(("dev", "place", "smoke")):
                continue
            yield f"{line}-v{int(m.group(2))}", line, int(m.group(2))


def cmd_import(a):
    """Past versions from the run cards (registry/runs) and the Referee's reports, as records marked imported, so the
    repeat check knows what was tried before 8.0. Safe to run again: what is recorded stays."""
    if ROLE:
        die("pcb runs the import once (8.0)")
    have_v = {v["id"] for v in load_all("versions")}
    found = {}
    for p in sorted((ROOT / "registry/runs").glob("*.json")) if (ROOT / "registry/runs").is_dir() else []:
        try:
            rc = json.loads(p.read_text(encoding="utf-8", errors="replace"))
        except ValueError:
            continue
        if not isinstance(rc, dict):
            continue
        cfg = rc.get("config") if isinstance(rc.get("config"), dict) else {}
        hit = next(vids_in(rc.get("run_id"), p.stem, rc.get("outputs"), rc.get("candidate"), json.dumps(cfg)), None)
        if not hit:
            continue
        vid, line, num = hit
        ts = dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%dT%H:%M:%S")
        rec = found.setdefault(vid, {"id": vid, "line": line, "v": num, "parent": "", "experiment": "",
                                     "summary": "", "stages": [], "commit": "", "registered": ts, "by": "import",
                                     "imported": True, "config": {}, "runs": []})
        rec["runs"].append(p.stem)
        rec["registered"] = min(rec["registered"], ts)
        hyp = one_line(rc.get("hypothesis"), 300)
        if hyp and len(hyp) > len(rec["summary"]):
            rec["summary"] = hyp
        if rc.get("commit") and not rec["commit"]:
            rec["commit"] = str(rc["commit"])[:40]
        for k, val in list(cfg.items())[:30]:
            rec["config"].setdefault(str(k)[:40], val if isinstance(val, (int, float, bool)) or val is None else one_line(json.dumps(val) if not isinstance(val, str) else val, 80))
    verdicts = {}
    rep = ROOT / "scoreboard/reports"
    for p in sorted(rep.glob("*.json")) if rep.is_dir() else []:
        try:
            r = json.loads(p.read_text(encoding="utf-8", errors="replace"))
        except ValueError:
            continue
        if not isinstance(r, dict):
            continue
        hit = next(vids_in(r.get("candidate"), r.get("id"), p.stem), None)
        if not hit:
            continue
        lg = r.get("line_gain") if isinstance(r.get("line_gain"), dict) else {}
        v = str(lg.get("verdict") or "").lower()
        dec = str(r.get("decision") or "").lower()
        verdicts[hit[0]] = "gain" if v == "yes" or dec.startswith("promot") else ("no-gain" if v == "no" or dec.startswith("reject") else verdicts.get(hit[0], ""))
    by_line = {}
    for vid, rec in found.items():
        by_line.setdefault(rec["line"], []).append(rec)
    n_v = n_e = 0
    exps = []
    for line, recs in by_line.items():
        recs.sort(key=lambda r: r["v"])
        prev = None
        for rec in recs:
            if prev:
                rec["parent"] = prev["id"]
            prev = rec
            if verdicts.get(rec["id"]):
                rec["verdict_before_v8"] = verdicts[rec["id"]]
            if rec["id"] in have_v:
                continue
            exps.append(rec)
    exps.sort(key=lambda r: r["registered"])
    have_e = {e.get("versions", [""])[0] for e in load_all("experiments") if e.get("imported") and e.get("versions")}
    for rec in exps:
        if rec["summary"] and rec["id"] not in have_e:
            e = {"id": next_id("experiments", "E"), "title": one_line(rec["summary"], 140), "directive": "",
                 "line": rec["line"], "lever": guess_lever(rec["line"], rec["summary"] + " " + json.dumps(rec["config"])),
                 "hypothesis": rec["summary"], "change": "", "check": "", "budget": 0, "steps": [],
                 "status": "done", "versions": [rec["id"]], "verdict": rec.get("verdict_before_v8") or "inconclusive",
                 "result": "", "lesson": "", "created": rec["registered"], "ended": rec["registered"], "by": "import",
                 "imported": True}
            save("experiments", e)
            rec["experiment"] = e["id"]
            n_e += 1
        save("versions", rec)
        n_v += 1
    print(f"imported {n_v} versions and {n_e} experiments from before 8.0")


# ------------------------------------------------------------------ pcb 8.6: the strategy model
STRATEGY_ASKS = LAB / "strategy.jsonl"   # the lead's requests for a strategy step (lab.py think); pcb reads them


def strategy_steps():
    """The lead's steps that pcb ran on the strategy model: (ts, why, the model that did the work) from the step records."""
    out = []
    try:
        lines = (ROOT / "registry/tokens.jsonl").read_text(encoding="utf-8", errors="replace").splitlines()[-3000:]
    except OSError:
        return out
    for line in lines:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not isinstance(r, dict) or not r.get("model_asked") or r.get("dry_run"):
            continue
        bm = r.get("by_model") if isinstance(r.get("by_model"), dict) else {}
        ran = max(bm, key=lambda k: sum((bm[k] or {}).get(x) or 0 for x in ("inputTokens", "outputTokens", "cacheReadInputTokens",
                                                                              "cacheCreationInputTokens")), default="")
        out.append((str(r.get("ts") or ""), str(r.get("strategy_why") or ""), ran, str(r.get("model_asked"))))
    return out


def strategy_lines():
    steps = strategy_steps()
    out = ["STRATEGY STEPS (8.6: pcb runs your step on Fable 5.2 when a decision is due; ask for one with lab.py think)"]
    if steps:
        ts, why, ran, asked = steps[-1]
        m = re.match(r"claude-([a-z]+)-(\d+)-(\d+)$", ran or asked or "")
        on = f"{m.group(1).title()} {m.group(2)}.{m.group(3)}" if m else (ran or asked)
        today = sum(1 for s in steps if s[0][:10] == now()[:10])
        out.append(f"  the last: {ts[:16].replace('T', ' ')} on {on}" + (f" ({one_line(why, 120)})" if why else "")
                   + f"; {today} today")
    else:
        out.append("  none yet")
    last = steps[-1][0] if steps else ""
    asks = [a for a in jsonl_rows(STRATEGY_ASKS) if str(a.get("ts") or "") > last]
    for a in asks[-3:]:
        out.append(f"  asked by the {a.get('by') or '?'} {str(a.get('ts') or '')[:16].replace('T', ' ')}, waiting: "
                   f"{one_line(a.get('why'), 140)}")
    return out


def jsonl_rows(p):
    rows = []
    try:
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r, dict):
                rows.append(r)
    except OSError:
        pass
    return rows


def cmd_think(a):
    """Ask for a strategy step: pcb runs the lead's next step on the strategy model (at most 3 a day, 3 hours apart)."""
    why = one_line(" ".join(a.why or []), 400)
    if not why:
        die('lab.py think "<the decision that needs it, and why now>"')
    LAB.mkdir(parents=True, exist_ok=True)
    with STRATEGY_ASKS.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": now(), "by": ROLE or "owner", "cycle": CYCLE, "why": why}) + "\n")
    print("asked: pcb runs the lead's next step on the strategy model (Fable 5.2) if today's 3 aren't used; "
          "lab.py brief shows it waiting until then")


# ------------------------------------------------------------------ command line
def main(argv=None):
    ap = argparse.ArgumentParser(prog="tools/lab.py", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("brief")
    sub.add_parser("check")
    sub.add_parser("import-history")
    th = sub.add_parser("think", help="ask for a strategy step (pcb 8.6)")
    th.add_argument("why", nargs="*")
    d = sub.add_parser("directive")
    d.add_argument("op", choices=["list", "show", "add", "read", "ask", "done", "close", "reopen", "answer"])
    d.add_argument("id", nargs="?")
    d.add_argument("--all", action="store_true")
    for k in ("text", "when", "source", "reading", "plan", "question", "result", "exp", "note"):
        d.add_argument("--" + k, default="")
    e = sub.add_parser("exp")
    e.add_argument("op", choices=["similar", "new", "list", "show", "step", "verdict", "stop", "budget", "card"])
    e.add_argument("id", nargs="?")
    e.add_argument("--all", action="store_true")
    for k in ("title", "lever", "hypothesis", "change", "check", "directive", "line", "why-new", "why-budget", "bugfix",
              "note", "verdict", "result", "lesson", "why", "version", "task", "target", "diagnosis",
              "task-desc", "inputs", "label", "data", "metric", "baseline-name", "baseline", "train", "heldout",
              "failure"):
        e.add_argument("--" + k, default="")
    e.add_argument("--budget", type=int, default=0)
    e.add_argument("--add", type=int, default=0)
    v = sub.add_parser("version")
    v.add_argument("op", choices=["add", "show", "stages", "diff", "list"])
    v.add_argument("id", nargs="?")
    for k in ("parent", "exp", "summary", "stages", "like", "commit", "vs", "line"):
        v.add_argument("--" + k, default="")
    v.add_argument("--set", action="append", default=[])
    v.add_argument("--backfill", action="store_true", help="a version from before 8.0: its map, read from its code")
    v.add_argument("--first", action="store_true", help="the first version of a new line")
    v.add_argument("--replace", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "exp" and a.op == "similar" and not a.id:
        die('lab.py exp similar "<the idea in a sentence>"')
    if a.cmd == "exp" and a.op == "similar":
        a.text = a.id
    if a.cmd in ("directive", "exp", "version") and a.op not in ("list", "add", "new", "similar") and not a.id:
        die(f"lab.py {a.cmd} {a.op} <id>")
    if a.cmd == "version" and a.op == "add" and not a.id:
        die("lab.py version add <line>-v<N> ...")
    {"brief": cmd_brief, "check": cmd_check, "import-history": cmd_import, "directive": cmd_directive,
     "exp": cmd_exp, "version": cmd_version, "think": cmd_think}[a.cmd](a)


if __name__ == "__main__":
    main()
