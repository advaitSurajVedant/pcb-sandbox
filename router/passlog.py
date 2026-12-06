"""Post-hoc Freerouting pass log (E588): Freerouting already stamps every line with local wall time; the pinned router
keeps its logs in <work>/**/freerouting*.log. This reads them after a route and writes, beside them,
fr_raw.log (each line prefixed with seconds since the route's start) and fr_passes.jsonl {file, pass, unrouted, t_s}.
Touches no router code and no running process; never raises."""
import json
import re
import time
from pathlib import Path

TS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\.(\d{3}) ")
PASS = re.compile(r"Auto-routing pass #(\d+) .*?\((\d+) unrouted")


def line_t(line):
    """Epoch seconds (local time) of a Freerouting log line, or None."""
    m = TS.match(line)
    if not m:
        return None
    return time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")) + int(m.group(2)) / 1000.0


def convert(lines, t0, name=""):
    """-> (raw lines prefixed '[  12.3s] ', pass rows). Lines without a stamp inherit the previous one."""
    raw, rows, last = [], [], None
    for ln in lines:
        ln = ln.rstrip("\n")
        t = line_t(ln)
        if t is not None:
            last = t
        pre = "[%7.1fs] " % (last - t0) if last is not None else "[      ?s] "
        raw.append(pre + ln)
        m = PASS.search(ln)
        if m and t is not None:
            rows.append({"file": name, "pass": int(m.group(1)), "unrouted": int(m.group(2)), "t_s": round(t - t0, 2)})
    return raw, rows


def write(work, t0):
    """Collect <work>/**/freerouting*.log. Returns the number of pass rows, or -1 on any error."""
    try:
        work = Path(work)
        raw, rows = [], []
        for f in sorted(work.rglob("freerouting*.log")):
            r, p = convert(f.read_text(errors="replace").splitlines(), t0, str(f.relative_to(work)))
            raw += ["# " + str(f.relative_to(work))] + r
            rows += p
        (work / "fr_raw.log").write_text("\n".join(raw) + "\n")
        (work / "fr_passes.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
        return len(rows)
    except Exception:
        return -1
