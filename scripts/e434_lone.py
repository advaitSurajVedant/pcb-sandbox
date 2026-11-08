"""E434: lone-net Freerouting on Aleste's via-class opens. usage: e434_lone.py dsn outdir [clearance_um] [first] [last]"""
import re, sys, json, pathlib, subprocess, time
dsn, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
clr = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
lo = int(sys.argv[4]) if len(sys.argv) > 4 else 0
hi = int(sys.argv[5]) if len(sys.argv) > 5 else 999
nets = sorted({x['net'] for x in json.load(open('runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))['list'] if x['class'] == 'via'})
t = dsn.read_text(); i = t.index("(network"); head, rest = t[:i], t[i:]
cls = {}
for m in re.finditer(r'\n    \(class (.*?)\n      \(circuit\n        \(use_via (\S+)\)\n      \)\n      \(rule\n        \(width (\S+)\)\n        \(clearance (\S+)\)', rest, re.S):
    for n in re.findall(r'"[^"]+"|\S+', m.group(1))[1:]:
        cls[n.strip('"')] = (m.group(2), m.group(3), m.group(4))
rf = out / "res.json"
res = json.load(open(rf)) if rf.exists() else {}
for k, net in enumerate(nets):
    if not lo <= k < hi or net in res: continue
    km = [m.group(0) for m in re.finditer(r'\n    \(net ("[^"]+"|\S+)\n.*?\n    \)', rest, re.S) if m.group(1).strip('"') == net]
    via, w, c = cls.get(net, ('"Via[0-1]_1000:500_um"', '400', '200'))
    if clr: c = clr
    f = out / f"n{k}.dsn"
    f.write_text(head + "(network" + "".join(km) + f'\n    (class c "{net}"\n      (circuit\n        (use_via {via})\n      )\n      (rule\n        (width {w})\n        (clearance {c})\n      )\n    )\n  )\n)\n')
    t0 = time.time()
    try:
        p = subprocess.run(["tools/freerouting", "-de", str(f), "-do", str(out / f"n{k}.ses"), "-mp", "20", "-mt", "1"], capture_output=True, text=True, timeout=60)
        log = p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        log = "TIMEOUT"
    ses = out / f"n{k}.ses"; s = ses.read_text() if ses.exists() else ""
    (out / f"n{k}.log").write_text(log[-3000:])
    unr = re.findall(r'[^\n]*unrouted[^\n]*', log, re.I)[-1:]
    res[net] = dict(idx=k, cls=(via, w, c), vias=len(re.findall(r'\(via ', s)), wires=len(re.findall(r'\(wire', s)), secs=round(time.time() - t0), tail=[u[-120:] for u in unr], timeout=log == "TIMEOUT")
    print(k, net, res[net]['vias'], res[net]['wires'], res[net]['secs'], flush=True)
    json.dump(res, open(rf, "w"), indent=1)
