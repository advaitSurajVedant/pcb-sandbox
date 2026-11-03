"""E315: per bus net, designer mm vs input mm vs dsn fixed mm; vias; locked."""
import json, math, re
from pathlib import Path
R = Path(__file__).resolve().parents[1]
A = R / "runs/builder/e315/a_FIX"


def boardmm(p):
    t = Path(p).read_text()
    names = {int(a): (b or c) for a, b, c in re.findall(r'^\s*\(net (\d+) (?:"([^"]*)"|([^\s")]+))\)', t, re.M)}
    if "\n\t(segment\n" not in t:
        mm, vias = {}, {}
        for m in re.finditer(r'\(segment \(start ([\d.-]+) ([\d.-]+)\) \(end ([\d.-]+) ([\d.-]+)\).*?\(net (\d+)\)', t):
            n = names.get(int(m[5]), "")
            mm[n] = mm.get(n, 0) + math.hypot(float(m[3]) - float(m[1]), float(m[4]) - float(m[2]))
        for m in re.finditer(r'\n  \(via .*?\(net (\d+)\)', t):
            n = names.get(int(m[1]), "")
            vias[n] = vias.get(n, 0) + 1
        return mm, vias, {}
    mm, vias, locked = {}, {}, {}
    for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', t, re.S):
        b = m.group(1)
        s = re.search(r'\(start ([\d.-]+) ([\d.-]+)\)', b)
        e = re.search(r'\(end ([\d.-]+) ([\d.-]+)\)', b)
        n = names.get(int(re.search(r'\(net (\d+)\)', b).group(1)), "")
        mm[n] = mm.get(n, 0) + math.hypot(float(e[1]) - float(s[1]), float(e[2]) - float(s[2]))
        if "(locked yes)" in b:
            locked[n] = locked.get(n, 0) + 1
    for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', t, re.S):
        n = names.get(int(re.search(r'\(net (\d+)\)', m.group(1)).group(1)), "")
        vias[n] = vias.get(n, 0) + 1
    return mm, vias, locked


dm, dv, _ = boardmm(R / "runs/fixtures/Aleste-520EX_aleste/raw.kicad_pcb")
im, iv, il = boardmm(A / "input.kicad_pcb")
d = (A / "fr-work/board.dsn").read_text()
fm, fv, nf = {}, {}, {}
for m in re.finditer(r'\(wire \(path (\S+) \d+\s+([^)]*)\)\(net ("[^"]*"|[^\s)]+)\)\(type (\w+)\)', d):
    v = [float(x) / 1000 for x in m.group(2).split()]
    n = m.group(3).strip('"')
    if m.group(4) in ("fix", "protect"):
        fm[n] = fm.get(n, 0) + sum(math.hypot(v[i + 2] - v[i], v[i + 3] - v[i + 1]) for i in range(0, len(v) - 2, 2))
    else:
        nf[n] = nf.get(n, 0) + 1
for m in re.finditer(r'\(via \S+\s+[-\d.]+\s+[-\d.]+\s+\(net ("[^"]*"|[^\s)]+)\)\(type (\w+)\)', d):
    if m.group(2) in ("fix", "protect"):
        k = m.group(1).strip('"')
        fv[k] = fv.get(k, 0) + 1
cj = json.load(open(A / "copy.json"))["per_net"]
rows = []
for n, (nt, nv) in cj.items():
    rows.append(dict(net=n, copy_tracks=nt, copy_vias=nv, designer_mm=round(dm.get(n, 0), 1), input_mm=round(im.get(n, 0), 1),
                     dsn_fix_mm=round(fm.get(n, 0), 1), input_vias=iv.get(n, 0), dsn_fix_vias=fv.get(n, 0), locked_seg=il.get(n, 0)))


def S(k):
    return sum(r[k] for r in rows)


bad = [r for r in rows if r["input_mm"] > 0 and r["dsn_fix_mm"] < 0.9 * r["input_mm"]]
badv = [r for r in rows if r["dsn_fix_vias"] < r["input_vias"]]
out = dict(nets=len(rows), designer_mm=round(S("designer_mm")), input_mm=round(S("input_mm")), dsn_fix_mm=round(S("dsn_fix_mm")),
           input_vias=S("input_vias"), dsn_fix_vias=S("dsn_fix_vias"), nets_lt90=len(bad), nets_vias_short=len(badv),
           dsn_nonfixed_wires_on_these=sum(nf.get(r["net"], 0) for r in rows),
           worst=sorted(bad, key=lambda r: r["dsn_fix_mm"] - r["input_mm"])[:5], rows=rows)
(R / "runs/builder/e315/input_check.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k != "rows"})[:1800])
