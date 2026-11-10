import sys, json, subprocess
from pathlib import Path
W = Path(__file__).resolve().parents[1] / "runs/builder/e501/s3"
for c in ("c1", "c2", "c3"):
    subprocess.run([sys.executable, str(W.parents[0] / ".." / ".." / ".." / "scripts/e501_s3.py"), "build", c], capture_output=True)
    r = subprocess.run([sys.executable, "-m", "eval.compare", str(W / f"{c}_A.json"), str(W / f"{c}_B.json")], capture_output=True, text=True, cwd=W.parents[3])
    (W / f"{c}_cmp.txt").write_text(r.stdout + r.stderr)
    try:
        d = json.loads(r.stdout)
        rows = json.load(open(W / f"{c}_rows.json"))
        print(c, d["conditions"], "dom", d["dominates_t0_t3"], d["per_tier"], "T2", d["bootstrap"]["T2"], "dec", d["decision"])
        print(" rows(board,T2 b,a,T1 b,a,T3 b,a,vias b,a):", [x for x in rows if x[1] != x[2] or x[7] != x[8] or x[5] != x[6]])
    except Exception as e:
        print(c, "ERR", r.stdout[-300:], r.stderr[-300:])
