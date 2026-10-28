"""E191 repeat check: Freerouting, one thread, fixed pass count (-mp 3), same DSN twice; compare the sessions."""
import hashlib, os, re, subprocess, sys, tempfile
from pathlib import Path
root = Path(__file__).resolve().parents[1]
dsn = root / "runs/builder/e185/work/HW-ESP8266_Roomba_ESP8266_Roomba_panel_x_3/default/fr-work/board.dsn"
tmp = Path(os.environ.get("TMPDIR", tempfile.gettempdir()))
res = []
for k in (1, 2):
    ses = tmp / f"rep{k}.ses"
    ses.unlink(missing_ok=True)
    r = subprocess.run([str(root / "tools/freerouting"), "-de", str(dsn), "-do", str(ses), "-mt", "1", "-mp", "3"],
                       capture_output=True, text=True, timeout=540, cwd=tmp)
    t = ses.read_text() if ses.exists() else ""
    wires = len(re.findall(r"\(wire\b", t))
    vias = len(re.findall(r"\(via\b", t))
    un = re.findall(r"unrouted[^\d]*(\d+)", r.stdout + r.stderr)
    res.append((wires, vias, hashlib.md5(t.encode()).hexdigest()[:8], un[-1:] if un else None))
print(res, "same" if res[0] == res[1] else "different")
