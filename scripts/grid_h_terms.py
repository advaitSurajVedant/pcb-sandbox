"""pcb-no12 item 0: pwm-2420-lus (or another board) replays with ARC+MASK+one H term. usage: grid_h_terms.py <board-substring> <tag-prefix> <terms comma list, '+' joins>"""
import json, os, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
bs = [x for x in json.loads((R / "runs/builder/grid-v23/boards.json").read_text()) if sys.argv[1] in x["board"]]
b = bs[0]
sets = sys.argv[3].split(",")
ps = []
for st in sets:
    parts = ["ARC", "MASK"] + [t for t in st.split("+") if t != "none"]
    tag = sys.argv[2] + "_" + st
    env = dict(os.environ, GRIDX=",".join(parts))
    ps.append((st, tag, subprocess.Popen(["uv", "run", "python", str(R / "scripts/grid_h_board.py"), b["suite"], b["board"], b["dir"], "2", tag, ",".join(parts)],
                                         cwd=R, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
    if len(ps) == 4:
        for _, _, p in ps: p.wait()
        ps2 = ps; ps = []
        for st_, tag_, _ in ps2:
            f = R / "runs/builder/grid-v23b/rows" / f"{b['suite']}__{b['board']}__{tag_}.json"
            r = json.loads(f.read_text()) if f.exists() else {}
            print(st_, r.get("witness"), [x.get("after") for x in r.get("replays", [])], flush=True)
for st_, tag_, p in ps:
    p.wait()
    f = R / "runs/builder/grid-v23b/rows" / f"{b['suite']}__{b['board']}__{tag_}.json"
    r = json.loads(f.read_text()) if f.exists() else {}
    print(st_, r.get("witness"), [x.get("after") for x in r.get("replays", [])], flush=True)
