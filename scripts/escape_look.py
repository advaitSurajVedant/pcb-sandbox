import os, json, collections
B = "runs/eval/fr-keepout@v22-e7-c1/dev-v2"
have = 0
nodrc = 0
for b in sorted(os.listdir(B)):
    p = os.path.join(B, b)
    if not os.path.isdir(p):
        continue
    s0 = os.path.join(p, "s0")
    fs = os.listdir(s0) if os.path.isdir(s0) else []
    if "input.kicad_pcb" in fs and "input.kicad_pro" in fs:
        have += 1
    if any("drc" in f for f in fs):
        nodrc += 1
print("boards with input pcb+pro:", have, "with drc json:", nodrc)
