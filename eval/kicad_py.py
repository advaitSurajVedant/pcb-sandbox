"""KiCad 9.0.8 pcbnew operations, run under the system Python that ships the pcbnew module.

Used for suite normalization (resave) and by the Freerouting baseline adapter (DSN export, SES import).
The pcbnew version is checked on every call; a different KiCad is a protocol change and fails closed.

    run("resave", src_pcb, dst_pcb)            load + save (writes dst .kicad_pro/.kicad_prl too)
    run("export-dsn", pcb, dsn)
    run("import-ses", pcb, ses, dst_pcb)       load pcb, import SES, refill all zones, save as dst_pcb
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

KICAD_PYTHON = "/usr/bin/python3"
KICAD_VERSION = "9.0.8"


class KicadPyError(RuntimeError):
    pass


_SCRIPT = r'''
import json, sys
import pcbnew
want, op, args = sys.argv[1], sys.argv[2], sys.argv[3:]
if pcbnew.Version().split("+")[0] != want:
    print(json.dumps({"ok": False, "error": "pcbnew version " + pcbnew.Version()})); sys.exit(2)
b = pcbnew.LoadBoard(args[0])
out = {"ok": True}
if op == "resave":
    out["ok"] = bool(pcbnew.SaveBoard(args[1], b))
elif op == "export-dsn":
    out["ok"] = bool(pcbnew.ExportSpecctraDSN(b, args[1]))
elif op == "import-ses":
    out["ok"] = bool(pcbnew.ImportSpecctraSES(b, args[1]))
    if out["ok"]:
        zones = b.Zones()
        out["zones_filled"] = len(zones)
        if len(zones):
            pcbnew.ZONE_FILLER(b).Fill(zones)
        out["ok"] = bool(pcbnew.SaveBoard(args[2], b))
else:
    out = {"ok": False, "error": "unknown op " + op}
print(json.dumps(out))
'''


def run(op: str, *args, timeout: float = 600.0) -> dict:
    cmd = [KICAD_PYTHON, "-c", _SCRIPT, KICAD_VERSION, op, *map(str, args)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        raise KicadPyError(f"{op}: timeout after {timeout} s") from e
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    res = json.loads(lines[-1]) if lines else {"ok": False, "error": (p.stderr or "no output")[-300:]}
    if p.returncode != 0 or not res.get("ok"):
        raise KicadPyError(f"{op} {[Path(a).name for a in map(str, args)]}: {res.get('error', p.returncode)}")
    return res
