"""E402 s1 launcher (for tools/gpu-run): 3 identity runs per board, results appended to runs/builder/e402/res.jsonl."""
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / "runs/builder/e402"
out.mkdir(parents=True, exist_ok=True)
for b in ["Nunchuk", "PSLab", "karabas-nano", "Aleste"]:
    for k in "123":
        r = subprocess.run(["/usr/bin/python3", str(root / "scripts/e402_ident.py"), b, k],
                           capture_output=True, text=True, timeout=300, cwd=root)
        line = (r.stdout.strip().splitlines() or ['{"board": "%s", "run": "%s", "error": true}' % (b, k)])[-1]
        with open(out / "res.jsonl", "a") as f:
            f.write(line + "\n")
