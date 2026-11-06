"""E389 gate: 3 identity runs of every window (w0..w2) of 4 boards, boards in parallel.
Each run is kept as runs/builder/e391s2/ident/<board>_w<i>_r<k>.json; writes e389_gate3.json (starts per window)."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

D = "runs/builder/e391s2/ident"
BOARDS = ["Nunchuk", "Aleste", "karabas-nano", "PSLab"]


def one_board(b):
    for i in range(3):
        for k in (1, 2, 3):
            src = "%s/%s_w%d.json" % (D, b, i)
            if os.path.exists(src):
                os.remove(src)
            env = dict(os.environ, E391="ident")
            try:
                subprocess.run(["/usr/bin/python3", "scripts/window_clip.py", "run", b, "--only", str(i)], env=env,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=400)
            except subprocess.TimeoutExpired:
                pass
            if os.path.exists(src):
                shutil.move(src, "%s/%s_w%d_r%d.json" % (D, b, i, k))


with ThreadPoolExecutor(4) as ex:
    list(ex.map(one_board, BOARDS))
out = {}
for b in BOARDS:
    for i in range(3):
        s = []
        for k in (1, 2, 3):
            p = "%s/%s_w%d_r%d.json" % (D, b, i, k)
            s.append(json.load(open(p))[0].get("start") if os.path.exists(p) else None)
        out["%s_w%d" % (b, i)] = s
json.dump(out, open("runs/builder/e389/gate3.json", "w"))
print(json.dumps(out))
