"""E189 check 3: a fresh Referee-like layout (s0 holds only board/.kicad_dru/.kicad_pro); _start copies rule files from
the suite folder; key() scores a saved board placed in the arm folder. Process launch is stubbed."""
import sys, shutil, json, glob
from pathlib import Path
sys.path.insert(0, ".")
from router.fr_keepout import e182_both as E

base = Path("runs/builder/e189/fresh")
shutil.rmtree(base, ignore_errors=True)
suite = "dev-v2-rs2"
b = "pcbench__74Logic_SA_ADC_SA-ADC"
src = Path("runs/structure-freeze") / suite / b
s0 = base / "runs/eval/runX" / suite / b / "s0"
s0.mkdir(parents=True)
suitef = base / "runs/suites" / suite / b
suitef.mkdir(parents=True)
for f in src.iterdir():
    if f.name.startswith("input."):
        shutil.copyfile(f, suitef / f.name)
for f in ("input.kicad_pcb", "input.kicad_dru", "input.kicad_pro"):
    shutil.copyfile(src / f, s0 / f)
sd = E.suite_dir(s0 / "routed.kicad_pcb")
print("suite_dir ok:", sd == suitef.resolve())
_real = E.subprocess.Popen
E.subprocess.Popen = lambda *a, **k: None  # no routing
w = s0 / "e182_arms" / "v40"
E._start("v40", w, s0 / "input.kicad_pcb", 10, "1", [], sd)
E.subprocess.Popen = _real
print("copied:", sorted(p.name for p in w.iterdir()))
routed = ["runs/eval/fr-keepout@v52-e13-c1/dev-v2-rs2/" + b + "/s0/routed.kicad_pcb"]
print("routed src:", routed[:1])
shutil.copyfile(routed[0], w / "routed.kicad_pcb")
print("key:", E.key(w))
