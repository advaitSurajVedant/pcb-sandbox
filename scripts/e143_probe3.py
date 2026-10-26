"""E143 probe 3: CLI --router.scoring.default_undesired_direction_trace_cost. usage: e143_probe3.py <dsn> [secs]"""
import re, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
dsn = Path(sys.argv[1]).resolve()
secs = int(sys.argv[2]) if len(sys.argv) > 2 else 20
w = root / "runs/builder/e143/p"
arms = {"u1": "1", "u50": "50"}
for name, v in arms.items():
    ses = w / f"{name}.ses"
    ses.unlink(missing_ok=True)
    cmd = [str(root / "tools/freerouting"), "-de", str(dsn), "-do", str(ses), "-mt", "1",
           f"--router.job_timeout=00:00:{secs:02d}", f"--router.scoring.default_undesired_direction_trace_cost={v}"]
    with open(w / f"{name}.log", "w") as lo:
        subprocess.run(cmd, stdout=lo, stderr=subprocess.STDOUT, cwd=w, timeout=secs * 4 + 60)
    t = ses.read_text() if ses.exists() else ""
    st = {}
    for m in re.finditer(r"\(path (\S+) [\d.]+\s+([^)]*)\)", t):
        nums = [float(x) for x in m.group(2).split()]
        pts = list(zip(nums[0::2], nums[1::2]))
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            k = (m.group(1), "h" if y1 == y2 else "v" if x1 == x2 else "d")
            st[k] = st.get(k, 0) + abs(x2 - x1) + abs(y2 - y1)
    sc = re.findall(r"final score: ([\d.]+) \((\d+) unrouted", (w / f"{name}.log").read_text(errors="replace"))
    print(name, sc[-1:], "vias", len(re.findall(r"\(via ", t)), {f"{a}.{b}": int(x / 1000) for (a, b), x in sorted(st.items())})
