"""KiCad 9.0.8 pcbnew operations, run under the system Python that ships the pcbnew module.

Used for suite normalization (resave, refill) and by the Freerouting baseline adapter (DSN export, SES
import). The pcbnew version is checked on every call; a different KiCad is a protocol change and fails closed.

    run("resave", src_pcb, dst_pcb)            load + save (writes dst .kicad_pro/.kicad_prl too)
    run("refill", src_pcb, dst_pcb)            load, refill all zones, save as dst_pcb; returns
                                               {"ok", "zones_filled"} (kicad-cli 9.0.8 cannot refill)
    run("export-dsn", pcb, dsn)
    run("import-ses", pcb, ses, dst_pcb)       load pcb, import SES, put every footprint back where it was
                                               (KiCad applies the session's placement, which the DSN rounds
                                               to 0.1 um; footprints paired by list position, e5), refill all
                                               zones, save as dst_pcb

refill and import-ses fill zones with the same helper (pcbnew.ZONE_FILLER over b.Zones()).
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

def fill_zones(b):
    zones = b.Zones()
    if len(zones):
        pcbnew.ZONE_FILLER(b).Fill(zones)
    return len(zones)

b = pcbnew.LoadBoard(args[0])
out = {"ok": True}
if op == "resave":
    out["ok"] = bool(pcbnew.SaveBoard(args[1], b))
elif op == "refill":
    out["zones_filled"] = fill_zones(b)
    out["ok"] = bool(pcbnew.SaveBoard(args[1], b))
elif op == "export-dsn":
    out["ok"] = bool(pcbnew.ExportSpecctraDSN(b, args[1]))
elif op == "import-ses":
    # e5: pair footprints by list position, not by uuid. KiCad 4 boards repeat footprint uuids (all zero), and a
    # uuid-keyed restore moved every footprint of a shared uuid onto the last one's place (pcb-60c). The import
    # moves footprints but never adds, removes or reorders them; if the list changed anyway, fail closed.
    def ident(fp):
        return (fp.m_Uuid.AsString(), fp.GetReference())
    before = [(ident(fp), fp.GetPosition(), fp.GetOrientation(), fp.GetLayer()) for fp in b.GetFootprints()]
    out["ok"] = bool(pcbnew.ImportSpecctraSES(b, args[1]))
    out["footprints_restored"], out["footprints_flipped"] = 0, 0
    after = list(b.GetFootprints())
    if [ident(fp) for fp in after] != [x[0] for x in before]:
        print(json.dumps({"ok": False, "error": "footprint list changed by the SES import"})); sys.exit(3)
    for fp, (_, pos, ori, layer) in zip(after, before):  # the session's placement is rounded to 0.1 um
        if fp.GetLayer() != layer:
            out["footprints_flipped"] += 1
        if fp.GetPosition() != pos or fp.GetOrientation() != ori:
            fp.SetOrientation(ori)
            fp.SetPosition(pos)
            out["footprints_restored"] += 1
    if out["ok"]:
        out["zones_filled"] = fill_zones(b)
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
