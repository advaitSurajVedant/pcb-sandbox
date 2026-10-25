import glob, re, sys
for f in sorted(glob.glob("runs/eval/fr-keepout@v48-e12-r1/dev-v2-rs2/*/s0/input.kicad_pcb")):
    t = open(f).read()
    p, s, v = len(re.findall(r"\(pad ", t)), len(re.findall(r"\(segment", t)), len(re.findall(r"\(via", t))
    print(f.split("/")[-3][:40], p, s, v)
