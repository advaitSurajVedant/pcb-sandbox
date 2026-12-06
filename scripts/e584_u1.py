"""print U1's own at-line and its first property at-lines in three boards"""
import re, sys
V = "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2/OpenHardwareExG_Shield_OpenHardwareExG_Shield/"
for f in (V + "place/input.kicad_pcb", V + "placed.kicad_pcb", "runs/e584/arms/exg-u1-ours/placed.kicad_pcb"):
    t = open(f).read()
    i = t.index('(uuid "00000000-0000-0000-0000-0000548c604c")')
    seg = t[i - 200:i + 1500]
    print(f.split("/")[-2], re.findall(r"\(at [^)]*\)", seg)[:4])
