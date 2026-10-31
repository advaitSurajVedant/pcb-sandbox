"""E295 toy: does Freerouting avoid a fixed wire / continue from the free end of its own net's fixed wire?
usage: e295_toy.py <case: xfix|xprot|yfix|yprot> <outdir>"""
import re, subprocess, sys
from pathlib import Path
case, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
typ = "fix" if case.endswith("fix") else "protect"
if case=="none":
    wire = ""
elif case.startswith("x"):   # other-net wire across Y's straight path (x=10000, y 3000..17000)
    wire = "".join("(wire (path %s 200 10000 -3000 10000 -17000)(net X)(type %s))" % (l, typ) for l in ("F.Cu", "B.Cu"))
else:                      # Y's own wire from pad 1 halfway
    wire = "(wire (path F.Cu 200 2000 -10000 10000 -10000)(net Y)(type %s))" % typ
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
  (placement
    (component P
      (place U1 2000 -10000 front 0)
      (place U2 18000 -10000 front 0)
      (place U3 10000 -2000 front 0)
      (place U4 10000 -18000 front 0)
    )
  )
  (library
    (image P (pin Rnd 1 0 0))
    (padstack Rnd (shape (circle F.Cu 1000)) (shape (circle B.Cu 1000)) (attach off))
    (padstack "Via[0-1]_600:300_um" (shape (circle F.Cu 600)) (shape (circle B.Cu 600)) (attach off))
  )
  (network
    (net Y (pins U1-1 U2-1))
    (net X (pins U3-1 U4-1))
    (class kicad_default Y X (circuit (use_via "Via[0-1]_600:300_um")) (rule (width 200) (clearance 200)))
  )
  (wiring %s)
)
''' % wire
(out / "t.dsn").write_text(dsn)
r = subprocess.run(["tools/freerouting", "-de", str(out / "t.dsn"), "-do", str(out / "t.ses"), "-mp", "10", "-mt", "1"], capture_output=True, text=True)
print(r.returncode, (r.stdout + r.stderr)[-12000:].replace("\n", " | "))
