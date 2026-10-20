import shutil
from pathlib import Path
s = Path("runs/builder/pcb-ykr5/step1/cases"); d = Path("runs/builder/pcb-n67j/cases_e10"); r = Path("eval/suites/rs/dev-v2-rs2")
if d.exists(): shutil.rmtree(d)
shutil.copytree(s, d)
n = 0
for b in d.iterdir():
    if (r / b.name).is_dir():
        for f in ("input.kicad_dru", "input.kicad_pro", "input.rules.json"):
            shutil.copy(r / b.name / f, b / f); 
        n += 1
print("overwritten boards", n)
