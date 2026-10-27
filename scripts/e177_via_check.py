"""E177 step 2: short Freerouting run per DSN; count the 30 placed protect vias kept/connected. Prints one JSON line."""
import json, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path("runs/builder/e177")
CAP = 500
JT = "00:06:30"
cases = [("PSLab", "model"), ("PSLab", "plain"), ("120ch", "model"), ("120ch", "plain"), ("PSLab", "off")]
if len(sys.argv) > 2 and sys.argv[1] == "fix":
    cases = [(sys.argv[2], "fix")]


def run(c):
    b, a = c
    d = R / b / (a + ".dsn")
    ses = R / b / (a + ".ses")
    log = R / b / (a + ".log")
    if a == "fix":
        d.write_text((R / b / "model.dsn").read_text().replace("(type protect)", "(type fix)"))
    t = time.time()
    try:
        with open(log, "w") as f:
            subprocess.run(["tools/freerouting", "-de", str(d), "-do", str(ses), "-mt", "1",
                            "--router.job_timeout=" + JT], stdout=f, stderr=subprocess.STDOUT, timeout=CAP)
    except subprocess.TimeoutExpired:
        pass
    return c, time.time() - t


def unrouted(b, a):
    p = R / b / (a + ".log")
    m = re.findall(r"unrouted[^\d]*(\d+)", p.read_text(errors="replace")) if p.exists() else []
    return m[-1] if m else None


def analyse(b, a):
    dsn = (R / b / (a + ".dsn")).read_text()
    sp = R / b / (a + ".ses")
    vias = [(int(m[1]) * 10, int(m[2]) * 10, m[3].strip('"')) for m in
            re.finditer(r'\(via \S+ (-?\d+) (-?\d+) \(net ("[^"]*"|[^\s()]+)\) \(type (?:protect|fix)\)', dsn)]
    if not vias or not sp.exists():
        return {"n": len(vias), "ses": sp.exists(), "unrouted_log": unrouted(b, a)}
    ses = sp.read_text()
    wires, sv = [], []
    for blk in re.finditer(r'\n\s*\(net ("[^"]*"|[^\s()]+)(.*?)(?=\n\s*\(net |\Z)', ses, re.S):
        net = blk.group(1).strip('"')
        body = blk.group(2)
        for w in re.finditer(r'\(path (\S+) [\d.]+((?:\s+-?[\d.]+)+)\s*\)', body):
            n = list(map(float, w.group(2).split()))
            pts = list(zip(n[0::2], n[1::2]))
            wires.append((net, w.group(1), pts[0], pts[-1]))
        for v in re.finditer(r'\(via \S+ (-?[\d.]+) (-?[\d.]+)\)', body):
            sv.append((net, float(v.group(1)), float(v.group(2))))
    a0 = b0 = c0 = h = 0
    for x, y, net in vias:
        lay = {l for (n, l, p, q) in wires if n == net and any(abs(e[0] - x) < 200 and abs(e[1] - y) < 200 for e in (p, q))}
        hasv = any(n == net and abs(vx - x) < 200 and abs(vy - y) < 200 for n, vx, vy in sv)
        h += hasv
        if len(lay) >= 2 or (hasv and len(lay) >= 1):
            b0 += 1
        elif lay or hasv:
            c0 += 1
        else:
            a0 += 1
    return {"n": len(vias), "no_wire_touching": a0, "connected_both_layers": b0, "one_side_only": c0,
            "ses_vias_at_spot": h, "ses_wires": len(wires), "unrouted_log": unrouted(b, a)}


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as ex:
        times = list(ex.map(run, cases))
    out = {}
    for (b, a), t in times:
        out[b + "/" + a] = ({"unrouted_log": unrouted(b, a)} if a == "off" else analyse(b, a))
        out[b + "/" + a]["s"] = round(t)
    p = R / ("via_check_fix.json" if cases[0][1] == "fix" else "via_check.json")
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(out))
