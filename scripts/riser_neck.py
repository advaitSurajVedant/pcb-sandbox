"""pcb-6snn [measure]: can the 0.2 mm tracks of the riser trial board go back to 0.5 mm away from the pads?
Informational. No routing; copies of the stored ON board are edited and rule-checked.
usage: riser_neck.py control   controls 1a and 1b -> runs/builder/riser-neck/control.json
       riser_neck.py sweep     X in 1,2,3,5 with up to 3 rounds each -> runs/builder/riser-neck/sweep.json
Matching of NEW violations (README): key = (type, sorted (item description, x, y rounded to 0.01 mm)) over the
violation's items; a violation of the edited board is NEW when its key is not in the unedited board's rule check.
Only severity "error" counts as a NEW error; new warnings are listed apart.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
SRC = Path("runs/builder/riser-width-screen/on2")
OUT = Path("runs/builder/riser-neck")
NARROW, WIDE = 0.2, 0.5
XS = (1.0, 2.0, 3.0, 5.0)
_BR = re.compile(r"\[([^\]]*)\]")
_SEG = re.compile(r"\(segment\b.*?\(uuid [^)]*\)", re.S)


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def jobs_live() -> list[str]:
    root = Path("runs/jobs")
    if not root.exists():
        return []
    return [d for d in os.listdir(root) if not (root / d / "exit_code").exists()]


def target_nets() -> set[str]:
    from scripts.screen_width_riser import listed
    return {e["net"] for e in listed()}


def net_names(txt: str) -> dict[str, str]:
    return dict(re.findall(r'\(net (\d+) "([^"]*)"\)', txt))


def parse_segments(txt: str, nets: set[str]):
    """list of dicts of the narrow (0.2) segments of the target nets: span in txt, ends, net, length."""
    nn = net_names(txt)
    out = []
    for m in _SEG.finditer(txt):
        s = m.group(0)
        w = re.search(r"\(width ([\d.]+)\)", s)
        n = re.search(r"\(net (\d+)\)", s)
        a = re.search(r"\(start ([-\d.]+) ([-\d.]+)\)", s)
        b = re.search(r"\(end ([-\d.]+) ([-\d.]+)\)", s)
        if not (w and n and a and b):
            continue
        name = nn.get(n.group(1))
        if name not in nets:
            continue
        p, q = (float(a.group(1)), float(a.group(2))), (float(b.group(1)), float(b.group(2)))
        out.append({"span": m.span(), "w": float(w.group(1)), "net": name, "p": p, "q": q,
                    "len": math.dist(p, q)})
    return out


def seg_pt(p, q, c) -> float:
    (x1, y1), (x2, y2), (cx, cy) = p, q, c
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((cx - x1) * dx + (cy - y1) * dy) / L2))
    return math.hypot(cx - (x1 + t * dx), cy - (y1 + t * dy))


_PADS = r"""
import json, sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
o = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        q = p.GetPosition()
        o.setdefault(p.GetNetname(), []).append((q.x / 1e6, q.y / 1e6))
print(json.dumps(o))
"""


def pad_centres(path: Path) -> dict[str, list[tuple[float, float]]]:
    """pad centres per net name, read by the system Python that ships pcbnew (as eval/kicad_py.py does)."""
    import subprocess
    r = subprocess.run(["/usr/bin/python3", "-c", _PADS, str(path)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


def rewrite(txt: str, segs, widen_idx: set[int]) -> str:
    """set width 0.5 on the segments whose index is in widen_idx; nothing else changes."""
    parts, last = [], 0
    for i, s in enumerate(segs):
        a, b = s["span"]
        parts.append(txt[last:a])
        blk = txt[a:b]
        if i in widen_idx:
            blk = re.sub(r"\(width [\d.]+\)", f"(width {WIDE})", blk, count=1)
        parts.append(blk)
        last = b
    parts.append(txt[last:])
    return "".join(parts)


def vkey(v) -> tuple:
    return (v["type"], tuple(sorted((i.get("description", ""), round(i["pos"]["x"], 2), round(i["pos"]["y"], 2))
                                    for i in v.get("items", []))))


def rule_check(d: Path, pcb_name="routed.kicad_pcb") -> dict:
    """the call of screen_width_riser.route(), unchanged: drc.run(routed, rules_from=placed, POLICY, keep_json)."""
    if jobs_live():
        raise SystemExit(json.dumps({"word": "NOT MEASURED", "why": "a job is live"}))
    from eval import drc, metrics
    dest = d / "routed_drc.json"
    drc.run(d / pcb_name, rules_from=SRC / "placed.kicad_pcb", severity_overrides=metrics.POLICY, keep_json=dest)
    return json.loads(dest.read_text())


def types_count(drc: dict) -> dict:
    c: dict[str, int] = {}
    for v in drc.get("violations", []):
        c[v["type"]] = c.get(v["type"], 0) + 1
    return c


def new_of(drc: dict, base_keys: set) -> list:
    return [v for v in drc.get("violations", []) if vkey(v) not in base_keys]


def make_copy(d: Path, txt: str):
    d.mkdir(parents=True, exist_ok=True)
    (d / "routed.kicad_pcb").write_text(txt)
    shutil.copyfile(SRC / "routed.kicad_pro", d / "routed.kicad_pro")


def control():
    OUT.mkdir(parents=True, exist_ok=True)
    s0 = sha(SRC / "routed.kicad_pcb")
    nets = target_nets()
    txt = (SRC / "routed.kicad_pcb").read_text()
    segs = parse_segments(txt, nets)
    stored = json.loads((SRC / "routed_drc.json").read_text())
    res = {"label": "informational", "sha_before": s0, "nets": len(nets), "segments": len(segs),
           "all_0.2": all(abs(s["w"] - NARROW) < 1e-9 for s in segs)}
    # (a) unedited copy
    make_copy(OUT / "ctl_a", txt)
    da = rule_check(OUT / "ctl_a")
    res["a"] = {"open": len(da.get("unconnected_items", [])), "types": types_count(da),
                "types_stored": types_count(stored), "open_stored": len(stored.get("unconnected_items", []))}
    base_keys = {vkey(v) for v in da.get("violations", [])}
    res["a"]["pass"] = (res["segments"] == 323 and res["all_0.2"] and res["a"]["open"] == 7
                        and res["a"]["types"] == res["a"]["types_stored"])
    # (b) all 323 at 0.5 must produce a new error
    make_copy(OUT / "ctl_b", rewrite(txt, segs, set(range(len(segs)))))
    db = rule_check(OUT / "ctl_b")
    nb = [v for v in new_of(db, base_keys) if v.get("severity") == "error"]
    res["b"] = {"new_errors": len(nb), "by_type": types_count({"violations": nb}), "pass": len(nb) >= 1}
    res["sha_after"] = sha(SRC / "routed.kicad_pcb")
    res["PASS"] = bool(res["a"]["pass"] and res["b"]["pass"] and res["sha_before"] == res["sha_after"])
    (OUT / "control.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"PASS": res["PASS"], "segments": res["segments"], "a_open": res["a"]["open"],
                      "a_pass": res["a"]["pass"], "b_new_errors": res["b"]["new_errors"],
                      "sha_same": res["sha_before"] == res["sha_after"]}))


def sweep():
    ctl = json.loads((OUT / "control.json").read_text())
    if not ctl.get("PASS"):
        print(json.dumps({"word": "NOT MEASURED", "why": "control failed"}))
        return
    s0 = sha(SRC / "routed.kicad_pcb")
    nets = target_nets()
    txt = (SRC / "routed.kicad_pcb").read_text()
    segs = parse_segments(txt, nets)
    pads = pad_centres(SRC / "routed.kicad_pcb")
    base = json.loads((OUT / "ctl_a" / "routed_drc.json").read_text())
    base_keys = {vkey(v) for v in base.get("violations", [])}
    from scripts.screen_width_riser import listed
    targets_per_net: dict[str, int] = {}
    for e in listed():
        targets_per_net[e["net"]] = targets_per_net.get(e["net"], 0) + 1
    rows = {}
    for X in XS:
        near = []
        for s in segs:
            near.append(min((min(seg_pt(s["p"], s["q"], c) for c in pads.get(s["net"], [(1e9, 1e9)]))), 1e18) < X)
        back_narrow: set[str] = set()
        rounds = []
        for rnd in range(0, 4):  # round 0 = first run, then up to 3 corrections
            widen = {i for i, s in enumerate(segs) if not near[i] and s["net"] not in back_narrow}
            d = OUT / f"x{X:g}" / f"r{rnd}"
            make_copy(d, rewrite(txt, segs, widen))
            drc = rule_check(d)
            newv = new_of(drc, base_keys)
            errs = [v for v in newv if v.get("severity") == "error"]
            warns = [v for v in newv if v.get("severity") != "error"]
            named = set()
            for v in errs:
                for it in v.get("items", []):
                    named.update(n for n in _BR.findall(it.get("description", "")) if n in nets)
            neck = {s["net"] for i, s in enumerate(segs) if i in widen}
            kept = [s for i, s in enumerate(segs) if i not in widen]
            wid = [s for i, s in enumerate(segs) if i in widen]
            rounds.append({
                "round": rnd, "kept_narrow_segments": len(kept), "widened_segments": len(wid),
                "kept_narrow_mm": round(sum(s["len"] for s in kept), 1),
                "widened_mm": round(sum(s["len"] for s in wid), 1),
                "new_errors": len(errs), "new_errors_by_type": types_count({"violations": errs}),
                "new_warnings": len(warns), "unconnected": len(drc.get("unconnected_items", [])),
                "neck_nets": len(neck), "target_connections_on_neck_nets": sum(targets_per_net.get(n, 0) for n in neck),
                "nets_named_in_errors": sorted(named), "nets_back_to_narrow_whole": sorted(back_narrow),
                "errors_without_a_target_net": sum(1 for v in errs if not any(
                    n in nets for it in v.get("items", []) for n in _BR.findall(it.get("description", "")))),
            })
            if not errs or rnd == 3 or not (named - back_narrow):
                break
            back_narrow |= named
        rows[f"{X:g}"] = rounds
    s1 = sha(SRC / "routed.kicad_pcb")
    last = rows["2"][-1]
    if last["new_errors"] == 0 and last["neck_nets"] >= 25:
        word = "NECK-FEASIBLE"
    elif last["new_errors"] == 0 and last["neck_nets"] >= 9:
        word = "NECK-PARTIAL"
    else:
        word = "NECK-NO"
    if s0 != s1 or any(r["unconnected"] != 7 for rr in rows.values() for r in rr):
        word_note = "unconnected count moved or source changed"
    else:
        word_note = ""
    res = {"label": "informational", "word": word, "note": word_note, "sha_before": s0, "sha_after": s1,
           "rows": rows}
    (OUT / "sweep.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({"word": word, "note": word_note, "sha_same": s0 == s1,
                      "final_by_X": {k: {a: v[-1][a] for a in ("round", "new_errors", "neck_nets",
                                                               "target_connections_on_neck_nets", "unconnected")}
                                     for k, v in rows.items()}}))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    {"control": control, "sweep": sweep}.get(cmd, lambda: print(__doc__))()
