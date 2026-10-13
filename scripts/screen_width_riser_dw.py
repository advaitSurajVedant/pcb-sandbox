"""pcb-vbyw [measure]: designer's own track width on the riser's 33 listed nets (modes of screen_width_riser.py).
Informational; no line, builds no version, changes nothing under router/.
  screen_width_riser.py dw-prepare            own pad join -> join.json; on_net/ and on_board/ inputs
  screen_width_riser.py dw-control <folder>   input control (no routing) -> input_control_<folder>.json
  screen_width_riser.py dw-route <folder>     gate, load, ONE 300 s route, tiers, DRC, count, word -> result_<folder>.json
Folder: runs/builder/riser-designer-width/.
"""
from __future__ import annotations

import copy
import difflib
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

import screen_width_riser as sw

DW = Path("runs/builder/riser-designer-width")
DESIGNER = Path(f"runs/fixtures/{sw.BOARD}/raw.kicad_pcb")
EXPECT_TALLY = {0.25: 6, 0.275: 26, 0.3: 1}  # nets by the designer's narrowest width
EXPECT_ENTRIES = {0.25: 6, 0.275: 30, 0.3: 1}
TOL = 0.001


def _s(x) -> str:
    return str(x)


def parse_board(path: Path):
    """-> (pads {(ref, padnum): netname}, seg widths {net: [w]}, arc widths {net: [w]}), my own walk."""
    from eval import sexpr
    t = sexpr.parse_file(path)
    names = {}
    for n in t:
        if isinstance(n, list) and len(n) >= 3 and _s(n[0]) == "net":
            names[_s(n[1])] = _s(n[2])
    pads, seg, arc = {}, {}, {}
    for n in t:
        if not (isinstance(n, list) and n):
            continue
        h = _s(n[0])
        if h in ("footprint", "module"):
            ref = None
            for c in n:
                if isinstance(c, list) and len(c) > 2:
                    if (_s(c[0]) == "property" and _s(c[1]) == "Reference") or (_s(c[0]) == "fp_text" and _s(c[1]) == "reference"):
                        ref = _s(c[2])
            for c in n:
                if isinstance(c, list) and c and _s(c[0]) == "pad":
                    net = None
                    for d in c:
                        if isinstance(d, list) and d and _s(d[0]) == "net":
                            net = _s(d[2]) if len(d) > 2 else names.get(_s(d[1]))
                    if net:
                        pads[(ref, _s(c[1]))] = net
        elif h in ("segment", "arc"):
            w = nn = None
            for c in n:
                if isinstance(c, list) and len(c) > 1:
                    if _s(c[0]) == "width":
                        w = float(_s(c[1]))
                    elif _s(c[0]) == "net":
                        nn = _s(c[2]) if len(c) > 2 else names.get(_s(c[1]), _s(c[1]))
            if w is not None and nn is not None:
                (seg if h == "segment" else arc).setdefault(nn, []).append(w)
    return pads, seg, arc


def designer_join(ours: Path | None = None, des: Path = DESIGNER) -> dict:
    ours = ours or sw.RUN1 / "placed.kicad_pcb"
    op, _, _ = parse_board(ours)
    dp, dseg, darc = parse_board(des)
    ent = sw.listed()
    rows = {}
    for n in sorted({e["net"] for e in ent}):
        keys = [k for k, v in op.items() if v == n]
        dn: dict[str, int] = {}
        for k in keys:
            if k in dp:
                dn[dp[k]] = dn.get(dp[k], 0) + 1
        dnet = max(dn, key=dn.get) if dn else None
        ws = sorted(set(dseg.get(dnet, []))) if dnet else []
        rows[n] = {"our_pads": len(keys), "joined": sum(dn.values()), "des_nets": len(dn), "des_net": dnet,
                   "d_min": ws[0] if ws else None, "d_max": ws[-1] if ws else None,
                   "listed": sum(1 for e in ent if e["net"] == n)}
    return {"rows": rows, "n_entries": len(ent),
            "designer_board_min_seg": min((w for v in dseg.values() for w in v), default=None),
            "designer_board_min_arc": min((w for v in darc.values() for w in v), default=None)}


def class_name(prefix: str, w: float) -> str:
    return f"{prefix}_{round(w * 1000)}"


def edit_pro_classes(pro: dict, groups: dict, prefix: str) -> dict:
    """each group's nets (width mm -> set of nets) move to a copy of Default with that track_width; classes ordered
    Default first, then by name (the pcb-0cxr step 3 lesson: T0 compares the order); nothing else changes."""
    p = copy.deepcopy(pro)
    ns = p["net_settings"]
    base = next(c for c in ns["classes"] if c["name"] == "Default")
    where = {n: w for w, g in groups.items() for n in g}
    for w in groups:
        c = copy.deepcopy(base)
        c["name"], c["track_width"] = class_name(prefix, w), w
        ns["classes"].append(c)
    ns["classes"].sort(key=lambda c: (c["name"] != "Default", c["name"]))
    pats = ns.get("netclass_patterns") or []
    seen = set()
    for q in pats:
        if q["pattern"] in where:
            q["netclass"] = class_name(prefix, where[q["pattern"]])
            seen.add(q["pattern"])
    pats += [{"netclass": class_name(prefix, where[n]), "pattern": n} for n in sorted(set(where) - seen)]
    ns["netclass_patterns"] = pats
    return p


def prepare():
    j = designer_join()
    rows = j["rows"]
    tally: dict = {}
    for n, r in rows.items():
        tally.setdefault(r["d_min"], []).append(n)
    got = {k: len(v) for k, v in tally.items()}
    ents = {k: sum(rows[n]["listed"] for n in v) for k, v in tally.items()}
    ok = (len(rows) == 33 and j["n_entries"] == 37 and all(r["des_nets"] == 1 and r["d_min"] is not None for r in rows.values())
          and got == EXPECT_TALLY and ents == EXPECT_ENTRIES)
    DW.mkdir(parents=True, exist_ok=True)
    out = {"JOIN_OK": ok, "nets_joined": len(rows), "tally_nets": {str(k): v for k, v in got.items()},
           "tally_entries": {str(k): v for k, v in ents.items()},
           "designer_board_min_seg": j["designer_board_min_seg"], "designer_board_min_arc": j["designer_board_min_arc"],
           "rows": rows}
    (DW / "join.json").write_text(json.dumps(out, indent=1))
    if not ok:
        print(json.dumps({"word": "NOT MEASURED", "why": "join or tally differs", "tally_nets": out["tally_nets"],
                          "rows": {n: (r["d_min"], r["d_max"], r["des_nets"]) for n, r in rows.items()}})[:1500])
        return
    src = sw.RUN1 / "placed.kicad_pcb"
    assert hashlib.sha256(src.read_bytes()).hexdigest().startswith(sw.SHA_PREFIX)
    pro = json.loads((sw.RUN1 / "placed.kicad_pro").read_text())
    allnets = {n for v in tally.values() for n in v}
    for name, groups, prefix in (("on_net", {w: set(v) for w, v in tally.items()}, "dnet"),
                                 ("on_board", {j["designer_board_min_seg"]: allnets}, "dboard")):
        d = DW / name
        d.mkdir(exist_ok=True)
        shutil.copyfile(src, d / "placed.kicad_pcb")
        (d / "placed.kicad_pro").write_text(json.dumps(edit_pro_classes(pro, groups, prefix), indent=2) + "\n")
    print(json.dumps({"JOIN_OK": True, "tally_nets": out["tally_nets"], "tally_entries": out["tally_entries"],
                      "board_min": j["designer_board_min_seg"]}))


def expect(name: str) -> dict:
    j = json.loads((DW / "join.json").read_text())
    if name == "on_net":
        return {n: r["d_min"] for n, r in j["rows"].items()}
    return {n: j["designer_board_min_seg"] for n in j["rows"]}


def control(name: str) -> dict:
    stored = (sw.RUN1 / "fr-work" / "board.dsn").read_text()
    w = DW / "ctrl" / name
    w.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(DW / name / "placed.kicad_pcb", w / "board.kicad_pcb")
    shutil.copyfile(DW / name / "placed.kicad_pro", w / "board.kicad_pro")
    t_on = sw.build_input(w / "board.kicad_pcb", w / "board.dsn")
    exp = expect(name)
    cs, co = sw.classes(stored), sw.classes(t_on)
    stored_class = {n: (k, v["width"]) for k, v in cs.items() for n in v["nets"]}
    on_class = {n: (k, v["width"]) for k, v in co.items() for n in v["nets"]}
    sc = {c for v in cs.values() for c in v["clearances"]}
    bad_listed = {n: on_class.get(n) for n, wd in exp.items()
                  if n not in on_class or on_class[n][1] is None or abs(on_class[n][1] - wd * 1000) > 1e-6}
    bad_other = {n: (stored_class[n], on_class.get(n)) for n in stored_class
                 if n not in exp and on_class.get(n) != stored_class[n]}
    new_cls = [k for k in co if k not in cs]
    clr_bad = [k for k in new_cls if not set(co[k]["clearances"]) <= sc]
    a, b = sw.strip_classes(sw.norm(stored)).splitlines(), sw.strip_classes(sw.norm(t_on)).splitlines()
    diff = [x for x in difflib.unified_diff(a, b, lineterm="", n=0)
            if not x.startswith(("---", "+++", "@@")) and x[1:].strip()]
    by_w: dict = {}
    for n in exp:
        wd = on_class.get(n, (None, None))[1]
        by_w[str(wd)] = by_w.get(str(wd), 0) + 1
    res = {"folder": name,
           "on_classes": {k: {"n": len(v["nets"]), "width": v["width"], "clearances": v["clearances"]} for k, v in co.items()},
           "stored_classes": {k: {"n": len(v["nets"]), "width": v["width"]} for k, v in cs.items()},
           "listed_nets_by_class_width": by_w, "listed_bad": bad_listed, "other_changed": bad_other,
           "new_class_clearance_not_stored": clr_bad, "outside_class_blocks_diff_lines": len(diff), "diff_head": diff[:8]}
    res["PASS"] = (not bad_listed and not bad_other and not clr_bad and not diff and len(exp) == 33 and bool(new_cls))
    (DW / f"input_control_{name}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("folder", "PASS", "listed_nets_by_class_width", "outside_class_blocks_diff_lines")}))
    return res


def count_by_class(drc: dict, exp: dict) -> dict:
    ln: dict = {}
    for e in sw.listed():
        ln[e["net"]] = ln.get(e["net"], 0) + 1
    o = sw.open_by_net(drc)
    out: dict = {}
    for n, k in ln.items():
        r = out.setdefault(str(exp[n]), {"entries": 0, "closed_strict": 0})
        r["entries"] += k
        r["closed_strict"] += max(0, k - o.get(n, 0))
    return out


def widths(routed: Path, exp: dict) -> dict:
    _, seg, arc = parse_board(routed)
    per, off = {}, {}
    for n, wd in exp.items():
        ws = sorted(set(seg.get(n, [])) | set(arc.get(n, [])))
        per[n] = {"widths": ws, "expected": wd, "one_width_ok": len(ws) == 1 and abs(ws[0] - wd) <= TOL,
                  "n_seg": len(seg.get(n, []))}
        if not per[n]["one_width_ok"]:
            off[n] = per[n]
    allw = [w for v in list(seg.values()) + list(arc.values()) for w in v]
    return {"all_listed_one_width": not off, "off_nets": off, "board_narrowest": min(allw) if allw else None, "per_net": per}


def word(c: dict, t0: bool, t1: int, wd: dict, base_types: set, pre: str):
    side = []
    if c["open"] > 19:
        side.append(f"open {c['open']} > 19")
    if not t0:
        side.append("T0 false")
    if t1 != 0:
        side.append(f"T1 {t1}")
    new = sorted(set(c["types"]) - base_types)
    if new:
        side.append(f"new types {new}")
    if not wd["all_listed_one_width"]:
        side.append(f"{len(wd['off_nets'])} nets not at one width = class width")
    s = c["closed_strict"]
    if s >= 30 and not side:
        return pre + "-PASS", side
    if s <= 7:
        return pre + "-NULL", side
    return pre + "-PART", side


def route(name: str):
    pre = "DESIGNER" if name == "on_net" else "BOARD"
    res_path = DW / f"result_{name}.json"
    g = sw.gate()
    if g:
        print(json.dumps({"word": "NOT MEASURED", "gate": g}))
        return
    ctl = DW / f"input_control_{name}.json"
    if not ctl.exists() or not json.loads(ctl.read_text())["PASS"]:
        print(json.dumps({"word": "NOT MEASURED", "why": "input control missing or failed"}))
        return

    def load() -> float:
        return float(Path("/proc/loadavg").read_text().split()[0])
    load0 = Path("/proc/loadavg").read_text().strip()
    waited = False
    if load() > 2.0:
        waited = True
        time.sleep(180)
        if load() > 2.0:
            res = {"word": "LOADED", "load_first": load0, "load_after_wait": Path("/proc/loadavg").read_text().strip()}
            res_path.write_text(json.dumps(res, indent=1))
            print(json.dumps(res))
            return
    up0 = Path("/proc/loadavg").read_text().strip()
    d = DW / name
    placed, routed = d / "placed.kicad_pcb", d / "routed.kicad_pcb"
    log = open(d / "router.log", "w")
    t0 = time.monotonic()
    p = subprocess.Popen(["uv", "run", "python", "-m", "router.fr_keepout", str(placed), str(routed), "300", "0"],
                         stdout=log, stderr=subprocess.STDOUT)
    try:
        p.wait(timeout=340)
    except subprocess.TimeoutExpired:
        p.kill()
    res = {"folder": name, "wall_s": round(time.monotonic() - t0, 1), "rc": p.returncode, "load_first": load0,
           "waited_180s": waited, "loadavg_before": up0, "loadavg_after": Path("/proc/loadavg").read_text().strip()}
    if not routed.exists() or p.returncode != 0:
        res.update(word="NOT MEASURED", why="the route did not finish")
        res_path.write_text(json.dumps(res, indent=1))
        print(json.dumps(res))
        return
    from eval import drc, metrics
    t = metrics.tiers(str(placed), str(routed))
    res.update(T2=t["T2_legal_completion"], T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T3=t["T3_drc_errors"],
               open_tier=t["detail"].get("unconnected_legal"))
    dest = d / "routed_drc.json"
    drc.run(routed, rules_from=placed, severity_overrides=metrics.POLICY, keep_json=dest)
    run1 = json.loads((sw.RUN1 / "routed_drc.json").read_text())
    dj = json.loads(dest.read_text())
    c = sw.count(dj, run1)
    exp = expect(name)
    res["count"] = c
    res["closed_by_class_width"] = count_by_class(dj, exp)
    base_types = {v["type"] for v in run1.get("violations", [])}
    res["run1_types"] = sorted(base_types)
    wd = widths(routed, exp)
    res["widths"] = {k: wd[k] for k in ("all_listed_one_width", "off_nets", "board_narrowest")}
    (d / "widths_per_net.json").write_text(json.dumps(wd["per_net"], indent=1))
    res["word"], res["side_failed"] = word(c, bool(res["T0"]), res["T1"], wd, base_types, pre)
    res_path.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("word", "side_failed", "T2", "T0", "T1", "T3", "wall_s")}
                     | {"closed_strict": c["closed_strict"], "closed_loose": c["closed_loose"], "open": c["open"],
                        "by_class": res["closed_by_class_width"], "board_narrowest": wd["board_narrowest"],
                        "one_width": wd["all_listed_one_width"]}))
