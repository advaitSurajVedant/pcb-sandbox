"""E497 toy: does Freerouting keep a per-net layer? 3 parallel straight links (through-hole pads) + 1 crosser.
usage: e497_toy.py <case> ; cases: none | uselayer | seedfix | seedprot  (links L1,L3 -> B.Cu, L2 -> F.Cu)
Writes runs/builder/e497/toy/<case>/ and prints mm per net per layer."""
import math, re, subprocess, sys
from pathlib import Path
SMD = len(sys.argv) > 2 and sys.argv[2] == "smd"
case = sys.argv[1]; out = Path("runs/builder/e497/toy") / (case + ("_smd" if SMD else "")); out.mkdir(parents=True, exist_ok=True)
LAYER = {"L1": "B.Cu", "L2": "F.Cu", "L3": "B.Cu"}
YS = {"L1": -6000, "L2": -10000, "L3": -14000}
wire = ""
if case.startswith("seed"):
    t = "fix" if case == "seedfix" else "protect"
    wire = ""
    for n, y in YS.items():
        if SMD and LAYER[n] == "B.Cu":
            wire += "(wire (path F.Cu 200 2000 %d 3500 %d)(net %s)(type %s))(via \"Via[0-1]_600:300_um\" 3500 %d (net %s)(type %s))(wire (path B.Cu 200 3500 %d 16500 %d)(net %s)(type %s))(via \"Via[0-1]_600:300_um\" 16500 %d (net %s)(type %s))(wire (path F.Cu 200 16500 %d 18000 %d)(net %s)(type %s))" % (y, y, n, t, y, n, t, y, y, n, t, y, n, t, y, y, n, t)
        else:
            wire += "(wire (path %s 200 2000 %d 18000 %d)(net %s)(type %s))" % (LAYER[n], y, y, n, t)
place = "".join("(place %s1 2000 %d front 0)(place %s2 18000 %d front 0)" % (n, y, n, y) for n, y in YS.items())
place += "(place X1 10000 -1000 front 0)(place X2 10000 -19000 front 0)"
pins = lambda n: "(net %s (pins %s1-1 %s2-1))" % (n, n, n)
cls = ""
if case == "uselayer":
    for n in YS:
        cls += "(class c%s %s (circuit (use_layer %s)) (rule (width 200) (clearance 200)))" % (n, n, LAYER[n])
    cls += "(class cX X (circuit (use_via \"Via[0-1]_600:300_um\")) (rule (width 200) (clearance 200)))"
else:
    cls = "(class kicad_default L1 L2 L3 X (circuit (use_via \"Via[0-1]_600:300_um\")) (rule (width 200) (clearance 200)))"
comps = "".join("(component P (place %s1 2000 %d front 0)(place %s2 18000 %d front 0))" % (n, y, n, y) for n, y in YS.items())
dsn = '''(pcb toy
  (parser (string_quote ") (space_in_quoted_tokens on) (host_cad KiCad) (host_version 9.0))
  (resolution um 1)
  (unit um)
  (structure
    (layer F.Cu (type signal) (property (index 0)))
    (layer B.Cu (type signal) (property (index 1)))
    (boundary (path pcb 0 0 0 0 -20000 20000 -20000 20000 0 0 0))
    (via "Via[0-1]_600:300_um")
    (rule (width 200) (clearance 200))
  )
  (placement (component P %s))
  (library
    (image P (pin Rnd 1 0 0))
    (padstack Rnd (shape (circle F.Cu 1000)) %s (attach off))
    (padstack "Via[0-1]_600:300_um" (shape (circle F.Cu 600)) (shape (circle B.Cu 600)) (attach off))
  )
  (network %s %s (net X (pins X1-1 X2-1)) %s)
  (wiring %s)
)
''' % (place, "" if SMD else "(shape (circle B.Cu 1000))", pins("L1"), pins("L2") + pins("L3"), cls, wire)
(out / "t.dsn").write_text(dsn)
r = subprocess.run(["tools/freerouting", "-de", str(out / "t.dsn"), "-do", str(out / "t.ses"), "-mp", "10", "-mt", "1"], capture_output=True, text=True)
ses = out / "t.ses"
if not ses.exists():
    print("NO SES", r.returncode, (r.stdout + r.stderr)[-600:].replace("\n", " | ")); sys.exit()
txt = ses.read_text()
res = {}
for nm, body in re.findall(r'\(net\s+("?[^\s")]+"?)(.*?)\n      \)', txt, flags=re.S):
    for l, pts in re.findall(r"\(path\s+(\S+)\s+\d+\s+([-\d\s.]+)\)", body):
        v = list(map(float, pts.split())); L = sum(math.hypot(v[i+2]-v[i], v[i+3]-v[i+1]) for i in range(0, len(v)-2, 2)) / 1000
        res.setdefault(nm, {}); res[nm][l] = round(res[nm].get(l, 0) + L, 1)
    res.setdefault(nm, {})["vias"] = len(re.findall(r"\(via ", body))
print(case, res)
