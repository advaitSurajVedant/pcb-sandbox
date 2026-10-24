"""E066 step2: lay every open on a stored board with the fine grid, DRC before/after. /usr/bin/python3
   scripts/e066_try.py <board> <scale> <min> [max_opens]"""
import json, sys, re, shutil, subprocess, time
sys.path.insert(0, ".")
from pathlib import Path
import pcbnew
from router.bundle_finish.blocked import Model
from router.bundle_finish.lay import lay

raw = json.load(open("runs/builder/e066/part0_raw.json"))
row = [r for r in raw if sys.argv[1] in r["board"] and r["run"] == 1][0]
src = Path(row["routed"].replace("/runs/wt/e11-v40-r1/", "/"))
out = Path("runs/builder/e066") / row["board"][:30]
B = re.compile(r"\[([^\]]*)\]")

def drc(board, dst):
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm", "-o", str(dst), str(board)],
                   capture_output=True, timeout=900)
    r = json.load(open(dst))
    return r

def conns(rep):
    c = []
    for v in rep.get("unconnected_items") or []:
        its = v.get("items") or []
        if len(its) == 2:
            n = [m.group(1) for m in (B.search(i.get("description") or "") for i in its) if m]
            if n:
                c.append((n[0], its[0], its[1]))
    return c

rep0 = json.load(open(out / "drc.json"))
cs = conns(rep0)[: int(sys.argv[4]) if len(sys.argv) > 4 else 99]
t0 = time.monotonic()
m = Model(src, float(sys.argv[2]), float(sys.argv[3]))
b = m.b
log = open("runs/builder/e066/moves.jsonl", "a")
kept = 0
def resolve(it, other):
    # -> (x, y, layer idx) of the item's connection point nearest `other` (mm)
    u = it["uuid"]
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            if pd.m_Uuid.AsString() == u:
                p = pd.GetPosition()
                return p.x / 1e6, p.y / 1e6, (0 if pd.IsOnLayer(pcbnew.F_Cu) else 1)
    for t in b.GetTracks():
        if t.m_Uuid.AsString() == u:
            ly = 0 if t.GetLayer() == pcbnew.F_Cu else 1
            if t.GetClass() == "PCB_VIA":
                p = t.GetPosition(); return p.x / 1e6, p.y / 1e6, ly
            e = [(t.GetStart().x / 1e6, t.GetStart().y / 1e6), (t.GetEnd().x / 1e6, t.GetEnd().y / 1e6)]
            e.sort(key=lambda q: (q[0] - other[0]) ** 2 + (q[1] - other[1]) ** 2)
            return e[0][0], e[0][1], ly
    return None

for net, ia, ib in cs:
    A = resolve(ia, (ib["pos"]["x"], ib["pos"]["y"])); Bq = resolve(ib, (ia["pos"]["x"], ia["pos"]["y"]))
    if not A or not Bq:
        continue
    pa, pb = A[:2], Bq[:2]
    r = m.solve(net, pa, pb, 1500000, A[2], Bq[2])
    rec = dict(board=row["board"][:30], net=net, reach=r["reach"], n_bundles=r.get("n_bundles"), kind="lay")
    if r["reach"] == "free":
        lay(b, net, pa, pb, r["path"])
        rec["laid"] = True
        kept += 1
    log.write(json.dumps(rec) + "\n")
dst = out / "fine.kicad_pcb"
shutil.copyfile(src, dst)
for ext in (".kicad_pro", ".kicad_dru"):
    if src.with_suffix(ext).exists():
        shutil.copyfile(src.with_suffix(ext), dst.with_suffix(ext))
pcbnew.SaveBoard(str(dst), b)
rep1 = drc(dst, out / "fine_drc.json")
def cnt(r):
    d = {}
    for k in ("violations", "unconnected_items"):
        for v in r.get(k) or []:
            t = v.get("type", "unconn") if k == "violations" else "unconnected"
            d[t] = d.get(t, 0) + 1
    return d
print(row["board"][:25], "laid", kept, "of", len(cs), "s", round(time.monotonic() - t0))
print("before", cnt(rep0))
print("after ", cnt(rep1))
