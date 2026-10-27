import sys, os, glob
from pathlib import Path
sys.path.insert(0, ".")
from router.fr_keepout import e161, keepout
d = Path("runs/e176chk/pcbench__wavegen_waveform-generator")
d.mkdir(parents=True, exist_ok=True)
cands = glob.glob("runs/e143/*/pcbench__wavegen_waveform-generator/input.kicad_pcb") + glob.glob("runs/eval/*/*/pcbench__wavegen_waveform-generator/input.kicad_pcb")
src = Path(cands[0])
r = e161.with_rules(src, d / "out.kicad_pcb")
print(src, r, r.with_suffix(".kicad_pro").is_file())
print(keepout.board_minima(r.with_suffix(".kicad_pro")))
