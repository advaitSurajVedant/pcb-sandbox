"""E260: local power fill. For each power open (net, a, b) of a finished board, try a small zone of its net: the box
around both pads + margin (1, 2, 4 mm), on each copper layer, pad connection thermal then solid. Keep the first that
removes that open with no new DRC error and no new short; else drop it. Uses pour.py's helpers (refill, DRC)."""
from __future__ import annotations

import json
import shutil
import subprocess
import time
from pathlib import Path

from eval import kicad_py
from router.fr_keepout import pour

HELPER = Path(__file__).with_name("local_fill_pcbnew.py")
MARGINS = (1.0, 2.0, 4.0)
CONNS = ("THERMAL", "FULL")


def _near(p, q, tol=0.6):
    return abs(p[0] - q[0]) <= tol and abs(p[1] - q[1]) <= tol


def has_open(opens, net, a, b) -> bool:
    for n, _ua, _ub, pa, pb in opens:
        if n == net and ((_near(pa, a) and _near(pb, b)) or (_near(pa, b) and _near(pb, a))):
            return True
    return False


def box(a, b, m):
    return (min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m)


def layers_of(board: Path) -> list[str]:
    return pour._pcbnew(["layers", str(board), "GND"])["order"]


def score(path: Path, inp: Path):
    from eval import drc, metrics
    from router.fr_keepout import fallback
    r = drc.run(path, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    return fallback.connections_pos(r["report"]), r["errors"], r["shorts"]


def local_fill(out, input_board, power_opens: list[dict], deadline: float, log=print) -> dict:
    """power_opens: autopsy 'list' entries (net, a, b). Edits `out` in place with the kept zones."""
    out, inp = Path(out), Path(input_board)
    cand = out.with_name(out.stem + "-lf.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), cand.with_suffix(ext))
    pro = inp.with_suffix(".kicad_pro")
    cur = score(out, inp)
    res = {"opens": len(power_opens), "joined": 0, "new_drc": 0, "tried": 0, "detail": []}
    lays = layers_of(out)
    used: set = set()
    for o in power_opens:
        net, a, b = o["net"], o["a"], o["b"]
        if not has_open(cur[0], net, a, b):
            # E260 s2: the DRC report can name the open by other pads; match by net, take a not-yet-tried open
            alt = [c for c in cur[0] if c[0] == net and (tuple(c[3]), tuple(c[4])) not in used]
            if not alt:
                res["detail"].append({"net": net, "a": a, "state": "closed in DRC before fill"})
                res["pre_closed"] = res.get("pre_closed", 0) + 1
                continue
            a, b = alt[0][3], alt[0][4]
        used.add((tuple(a), tuple(b)))
        got = None
        for m in MARGINS:
            for lay in [l for l in lays if l in ("F.Cu", "B.Cu", "Top", "Bottom", "Front", "Back") or True]:
                for conn in CONNS:
                    if time.monotonic() > deadline:
                        res["timeout"] = True
                        break
                    x0, y0, x1, y1 = box(a, b, m)
                    res["tried"] += 1
                    try:
                        p = subprocess.run(["/usr/bin/python3", str(HELPER), "box", str(out), str(cand), net, lay,
                                            str(x0), str(y0), str(x1), str(y1), conn, str(pro)],
                                           capture_output=True, text=True, timeout=300)
                        if p.returncode:
                            continue
                        kicad_py.run("refill", cand, cand)
                        new = score(cand, inp)
                    except Exception as e:
                        log("err", str(e)[:80])
                        continue
                    if new[1] <= cur[1] and new[2] <= cur[2] and len(new[0]) < len(cur[0]):
                        cand.replace(out)
                        cur = new
                        got = {"margin": m, "layer": lay, "conn": conn}
                        break
                    if len(new[0]) <= len(cur[0]) + 1:
                        res["detail"].append({"net": net, "a": a, "rejected": [m, lay, conn, new[1] - cur[1],
                                                                              new[2] - cur[2], len(new[0]) - len(cur[0])]})
                if got or res.get("timeout"):
                    break
            if got or res.get("timeout"):
                break
        if got:
            res["joined"] += 1
            res["detail"].append({"net": net, "a": a, **got})
        else:
            res["detail"].append({"net": net, "a": a, "state": "no join"})
        log(json.dumps(res["detail"][-1])[:200])
        if res.get("timeout"):
            break
    cand.unlink(missing_ok=True)
    res["errors_after"], res["opens_after"] = cur[1], len(cur[0])
    return res
