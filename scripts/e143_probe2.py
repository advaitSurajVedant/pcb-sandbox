"""E143 probe 2: does -dr with layer_rule take effect? usage: e143_probe2.py <dsn> [secs]. Prints per arm the score line,
vias, and wire mm per layer and orientation (h/v/diag) from the session."""
import re, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from router.fr_keepout import e143_settings as e
dsn = Path(sys.argv[1]).resolve()
secs = int(sys.argv[2]) if len(sys.argv) > 2 else 20
w = root / "runs/builder/e143/p"
layers = e._names(dsn.read_text())
arms = {"dir1000": (1000.0, set()), "dir1": (1.0, set())}
for name, (d, closed) in arms.items():
    rules = w / f"{name}.rules"
    rules.write_text(e.rules_text(layers, d, closed, None))
    ses = w / f"{name}.ses"
    ses.unlink(missing_ok=True)
    cmd = [str(root / "tools/freerouting"), "-de", str(dsn), "-do", str(ses), "-mt", "1", "-dr", str(rules),
           f"--router.job_timeout=00:00:{secs:02d}"]
    with open(w / f"{name}.log", "w") as lo:
        subprocess.run(cmd, stdout=lo, stderr=subprocess.STDOUT, cwd=w, timeout=secs * 4 + 60)
    log = (w / f"{name}.log").read_text(errors="replace")
    sc = re.findall(r"final score: ([\d.]+) \((\d+) unrouted", log)
    t = ses.read_text() if ses.exists() else ""
    nv = len(re.findall(r"\(via ", t))
    st = {}
    for m in re.finditer(r"\(path (\S+) [\d.]+\s+([^)]*)\)", t):
        nums = [float(x) for x in m.group(2).split()]
        pts = list(zip(nums[0::2], nums[1::2]))
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            k = (m.group(1), "h" if y1 == y2 else "v" if x1 == x2 else "d")
            st[k] = st.get(k, 0) + abs(x2 - x1) + abs(y2 - y1)
    print(name, sc[-1:], "vias", nv, {f"{a}.{b}": int(v / 1000) for (a, b), v in sorted(st.items())},
          "err" if "rror" in log else "")
