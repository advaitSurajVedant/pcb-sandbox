"""e9 zone refill (pcb-mrxc 2b-0a, lead ruling R2 of REVIEW c20261014-223635).

kicad-cli 9.0.8 `pcb drc` checks the zone fills stored in the file and cannot refill them. Under e9 every rule-set
board the scorer checks (a routed board in metrics.tiers, a reference board behind a designer list in
eval/rulesets.designer_list) gets its zones refilled under its rule set first, on the scorer's working copy:

    refill_tree(tree, rules_from, workdir) -> {"zones", "refilled", "pcbnew", "runtime_s"}

writes the tree with the rule set's .kicad_pro/.kicad_dru beside it (same stem), runs eval/refill_pcbnew.py under
PCBNEW_PYTHON (KiCad's pcbnew: fills every zone that is not a rule area, saves), and puts the new fills back into
`tree` zone by zone (matched by uuid; the fill flag set). Nothing else in the tree changes, so item uuids, footprint
places and all other copper stay byte for byte the scorer's own. The files on disk are never written (integrity
still compares them as written). Fails closed (RefillError) on a zone without a unique uuid, a zone count that
differs, or a pcbnew that is not the KiCad version the DRC uses (check_version).
"""
from __future__ import annotations

import json
import shutil
import subprocess
import time
from pathlib import Path

from eval import geom, sexpr

ROOT = Path(__file__).resolve().parent.parent
HELPER = ROOT / "eval" / "refill_pcbnew.py"
PCBNEW_PYTHON = "/usr/bin/python3"  # the system KiCad 9.0.8 that tools/kicad-cli runs (kicad-cli on PATH)
TIMEOUT_S = 300.0
PROJECT_EXTS = (".kicad_pro", ".kicad_dru")


class RefillError(ValueError):
    """The zones could not be refilled; never score the stored fills instead."""


def is_rule_area(zone) -> bool:
    return sexpr.find(zone, "keepout") is not None


def fillable(tree) -> list[list]:
    return [z for z in sexpr.children(tree, "zone") if not is_rule_area(z)]


def _by_uuid(zones) -> dict[str, list]:
    out: dict[str, list] = {}
    for z in zones:
        u = geom.uuid_of(z)
        if u is None or u in out:
            raise RefillError(f"zone without a unique uuid ({u})")
        out[u] = z
    return out


def _set_filled(zone) -> None:
    f = sexpr.find(zone, "fill")
    if f is None:
        zone.append(["fill", "yes"])
    elif not (len(f) > 1 and f[1] == "yes"):
        f.insert(1, "yes")


def refill_tree(tree, rules_from, workdir, only=None) -> dict:
    """In place: replace the fills of every fillable zone of `tree` by KiCad's fill under rules_from's project
    files (a board path or its stem: rules_from.with_suffix(.kicad_pro/.kicad_dru)). Returns a record.
    e11 (the pour rule, eval/pours.py): `only` = a set of zone uuids; KiCad fills every zone as always, but only
    those zones get KiCad's fill (a board without a rule set: its added zones only; the designer's keep theirs)."""
    zones = fillable(tree)
    if not zones:
        return {"zones": 0, "refilled": 0, "pcbnew": None, "runtime_s": 0.0}
    mine = _by_uuid(zones)
    if only is not None and not set(only) <= set(mine):
        raise RefillError(f"zone refill: zones {sorted(set(only) - set(mine))[:3]} are not fillable zones")
    wd = Path(workdir).resolve()
    src, out = wd / "refill-in.kicad_pcb", wd / "refill-out.kicad_pcb"
    src.write_text(sexpr.dump(tree) + "\n")
    rules = Path(rules_from)
    for ext in PROJECT_EXTS:
        p = rules.with_suffix(ext)
        if p.is_file():
            shutil.copyfile(p, src.with_suffix(ext))
    t0 = time.monotonic()
    try:
        cp = subprocess.run([PCBNEW_PYTHON, str(HELPER), str(src), str(out)], capture_output=True, text=True,
                            timeout=TIMEOUT_S, cwd=wd)
    except subprocess.TimeoutExpired as e:
        raise RefillError(f"zone refill timed out after {TIMEOUT_S}s") from e
    runtime = time.monotonic() - t0
    lines = [ln for ln in cp.stdout.splitlines() if ln.startswith("{")]
    if cp.returncode != 0 or not lines or not out.is_file():
        raise RefillError(f"zone refill failed (exit {cp.returncode}): {(cp.stdout + cp.stderr)[-400:]}")
    rec = json.loads(lines[-1])
    theirs = _by_uuid(fillable(sexpr.parse(out.read_text())))
    if set(theirs) != set(mine) or rec.get("zones") != len(mine):
        raise RefillError(f"zone refill: {len(mine)} zones in, {len(theirs)} out ({rec.get('zones')} filled)")
    refilled = 0
    if only is not None:
        mine = {u: z for u, z in mine.items() if u in only}
    for u, z in mine.items():
        fills = [c for c in theirs[u] if sexpr.head(c) in geom.FILL_KINDS]
        z[:] = [c for c in z if sexpr.head(c) not in geom.FILL_KINDS] + fills
        if fills:
            _set_filled(z)
            refilled += 1
    for p in (src, out, *(src.with_suffix(e) for e in PROJECT_EXTS)):
        p.unlink(missing_ok=True)
    return {"zones": len(mine), "refilled": refilled, "pcbnew": rec.get("pcbnew"), "runtime_s": round(runtime, 3)}


def check_version(rec: dict, kicad_version) -> None:
    """The refill and the DRC must be the same KiCad (fail closed otherwise)."""
    if rec.get("zones") and str(rec.get("pcbnew")) != str(kicad_version):
        raise RefillError(f"zone refill by pcbnew {rec.get('pcbnew')} but DRC by KiCad {kicad_version}")
