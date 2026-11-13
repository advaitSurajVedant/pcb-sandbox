import hashlib, sys, subprocess
from pathlib import Path
R = Path("runs/eval/fr-keepout@v69-e14-c1/dev-v2-rs2/pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield/s0")
B = Path("runs/builder/e524/s3/work/s2-base-OpenHardwareExG_Shield_OpenHardwareExG_Shield")
S = Path("runs/structure-freeze/dev-v2-rs2/pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield")
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:12] if p.exists() else "MISSING"
for n in ("input.kicad_pcb", "input.kicad_dru", "input.kicad_pro"):
    print(n, "ref", h(R/n), "bld", h(B/n), "src", h(S/n))
print("log tails")
for p in (R/"candidate.log", B/"log.txt"):
    print("==", p)
    L = p.read_text(errors="replace").splitlines()
    print("\n".join(L[:6]))
    print("...", len(L), "lines")
