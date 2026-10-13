"""pcb-0cxr [measure]: does a 0.2 mm track class on 33 nets open U1's escape connections of the riser board?
Informational; no line, builds no version, changes nothing under router/.
usage: screen_width_riser.py prepare   copy run 1's placed board + project to runs/builder/riser-width-screen/on/,
                                        move the 33 listed nets to class escape02 (track 0.2 mm)
       screen_width_riser.py control   input control (1c): router input of the ON folder vs run 1's stored board.dsn
                                        (pcbnew export only; no routing, no Java) -> input_control.json
       screen_width_riser.py counts    count control (1e) + baseline (1f) on stored files -> count_control.json, baseline.json
       screen_width_riser.py count <routed_drc.json>
       screen_width_riser.py route     STEP 2 only: gate, ONE 300 s route, tiers, DRC, count, word -> result.json
"""
from __future__ import annotations

import copy
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())
BOARD = "newer-motor-controllers_stm32f407riser"
RUN1 = Path("runs/eval/joint-search-v2-place-v2-e7-r1/place-v2") / BOARD
OUT = Path("runs/builder/riser-width-screen")
STEP3 = os.environ.get("SWS_STEP3") == "1"
ON = OUT / ("on2" if STEP3 else "on")
RESULT = OUT / ("result2.json" if STEP3 else "result.json")
RECOUNT = Path("runs/lead/review-194433/recount_g8c6.json")
JOB = Path("runs/jobs/fr-keepout-v23-e7-job1-20261012-193309")
SHA_PREFIX = "fade0683aa34"
CLASS = "escape02"
BASE_TYPES = {"silk_edge_clearance", "lib_footprint_issues", "text_height", "silk_over_copper", "silk_overlap"}
STORED = {  # 1e: stored routed_drc.json of this board, every one closes 0 of the 37
    "run1": RUN1,
    **{f"placement-v4-r{n}": Path(f"runs/eval/placement-v4-place-v2-e7-r{n}/place-v2") / BOARD for n in (1, 2, 3)},
    **{f"grid-{t}": Path(f"runs/eval/grid-place-v2-e7-{t}/place-v2") / BOARD for t in ("aa1", "aa2b", "aa3b")},
}
_BR = re.compile(r"\[([^\]]*)\]")


def listed():
    d = json.loads(RECOUNT.read_text())
    return [e for e in d["escape_entries_reading_P"] if e["board"] == BOARD]


# ---- counting (1d) ----
def item_nets(entry) -> set[str]:
    """the net is the text in square brackets of ANY item description (pad, PTH pad, track, via, zone)."""
    out = set()
    for it in entry.get("items", []):
        out.update(_BR.findall(it.get("description", "")))
    return out


def open_by_net(drc: dict) -> dict[str, int]:
    c: dict[str, int] = {}
    for e in drc.get("unconnected_items", []):
        for n in item_nets(e):
            c[n] = c.get(n, 0) + 1
    return c


def count(drc: dict, run1_drc: dict, entries=None) -> dict:
    entries = listed() if entries is None else entries
    ln: dict[str, int] = {}
    for e in entries:
        ln[e["net"]] = ln.get(e["net"], 0) + 1
    o, o1 = open_by_net(drc), open_by_net(run1_drc)
    strict = sum(max(0, k - o.get(n, 0)) for n, k in ln.items())
    loose = sum(min(k, max(0, o1.get(n, 0) - o.get(n, 0))) for n, k in ln.items())
    types = sorted({v["type"] for v in drc.get("violations", [])})
    return {"closed_strict": strict, "closed_loose": loose, "listed": sum(ln.values()), "nets": len(ln),
            "open": len(drc.get("unconnected_items", [])), "types": types}


def synthetic(run1_drc: dict, entries=None, first=19) -> dict:
    entries = listed() if entries is None else entries
    nets = {e["net"] for e in sorted(entries, key=lambda e: e["net"])[:first]}
    d = copy.deepcopy(run1_drc)
    d["unconnected_items"] = [e for e in d["unconnected_items"] if not (item_nets(e) & nets)]
    return d


# ---- prepare (1b) ----
def edit_pro(pro: dict, nets: set[str]) -> dict:
    p = copy.deepcopy(pro)
    ns = p["net_settings"]
    base = next(c for c in ns["classes"] if c["name"] == "Default")
    new = copy.deepcopy(base)
    new["name"], new["track_width"] = CLASS, 0.2
    ns["classes"].append(new)
    if STEP3:  # Default first, the others in name order
        ns["classes"].sort(key=lambda c: (c["name"] != "Default", c["name"]))
    pats, seen = ns.get("netclass_patterns") or [], set()
    for q in pats:
        if q["pattern"] in nets:
            q["netclass"] = CLASS
            seen.add(q["pattern"])
    pats += [{"netclass": CLASS, "pattern": n} for n in sorted(nets - seen)]
    ns["netclass_patterns"] = pats
    return p


def prepare():
    ent = listed()
    nets = {e["net"] for e in ent}
    assert len(ent) == 37 and len(nets) == 33, (len(ent), len(nets))
    src = RUN1 / "placed.kicad_pcb"
    assert hashlib.sha256(src.read_bytes()).hexdigest().startswith(SHA_PREFIX)
    ON.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, ON / "placed.kicad_pcb")
    pro = json.loads((RUN1 / "placed.kicad_pro").read_text())
    (ON / "placed.kicad_pro").write_text(json.dumps(edit_pro(pro, nets), indent=2) + "\n")
    print(json.dumps({"on": str(ON), "entries": 37, "nets": 33}))


# ---- input control (1c) ----
def build_input(pcb: Path, dsn: Path):
    """the lines of router/fr_keepout/__main__.py:53-71 (route()) up to dsn.write_text, no later step: no MASK_CLEARANCE
    (default off), no Freerouting. Called with kicad_py.run('export-dsn') (route():53)."""
    from eval import kicad_py, sexpr
    from router.fr_keepout import keepout
    kicad_py.run("export-dsn", pcb, dsn)
    items = keepout.netless_items(sexpr.parse_file(pcb))
    minima = keepout.board_minima(pcb.with_suffix(".kicad_pro"))
    text, _ = keepout.strip_permissive_keepouts(dsn.read_text(), keepout.permissive_zone_polygons(sexpr.parse_file(pcb)))
    text, _ = keepout.power_layers_to_signal(text)
    text = keepout.clamp_dsn(keepout.patch_dsn(text, items), minima)
    text, _ = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))
    dsn.write_text(text)
    return text


def _blocks(text: str, head: str):
    out, i = [], 0
    while True:
        i = text.find(head, i)
        if i < 0:
            return out
        d, j, q = 0, i, False
        while True:
            ch = text[j]
            if ch == '"':
                q = not q
            elif not q:
                d += {"(": 1, ")": -1}.get(ch, 0)
            j += 1
            if d == 0 and not q:
                break
        out.append((i, j))
        i = j


def classes(text: str) -> dict:
    res = {}
    for a, b in _blocks(text, "(class "):
        blk = text[a:b]
        toks = []
        for t in re.finditer(r'"[^"]*"|\(|[^\s()"]+', blk[1:]):
            if t.group(0) == "(":
                break
            toks.append(t.group(0).strip('"'))
        toks = toks[1:]
        w = re.search(r"\(width\s+([\d.]+)\)", blk)
        c = re.findall(r"\(clearance\s+([\d.]+)", blk)
        res[toks[0]] = {"nets": toks[1:], "width": float(w.group(1)) if w else None, "clearances": c}
    return res


def strip_classes(text: str) -> str:
    for a, b in reversed(_blocks(text, "(class ")):
        text = text[:a] + text[b:]
    return text


def norm(t: str) -> str:
    return re.sub(r'^\(pcb "[^"]*"', '(pcb "X"', t, count=1)


def control():
    stored = (RUN1 / "fr-work" / "board.dsn").read_text()
    w = OUT / "ctrl"
    w.mkdir(parents=True, exist_ok=True)
    nets = {e["net"] for e in listed()}
    res: dict = {"cited_calls": ["eval/kicad_py.py run('export-dsn') as router/fr_keepout/__main__.py:53",
                           "keepout.netless_items/board_minima/strip_permissive_keepouts/power_layers_to_signal/"
                           "patch_dsn/clamp_dsn/inflate_edge_keepouts as __main__.py:54-71 (not route())"]}
    # control of the control: the OFF placed board rebuilt the same way equals the stored file
    off = w / "off"
    off.mkdir(exist_ok=True)
    shutil.copyfile(RUN1 / "placed.kicad_pcb", off / "board.kicad_pcb")
    shutil.copyfile(RUN1 / "placed.kicad_pro", off / "board.kicad_pro")
    t_off = build_input(off / "board.kicad_pcb", off / "board.dsn")
    res["off_rebuild_equals_stored"] = norm(t_off) == norm(stored)
    on = w / "on"
    on.mkdir(exist_ok=True)
    shutil.copyfile(ON / "placed.kicad_pcb", on / "board.kicad_pcb")
    shutil.copyfile(ON / "placed.kicad_pro", on / "board.kicad_pro")
    t_on = build_input(on / "board.kicad_pcb", on / "board.dsn")
    cs, co = classes(stored), classes(t_on)
    res["stored_classes"] = {k: {"n": len(v["nets"]), "width": v["width"], "clearances": v["clearances"]} for k, v in cs.items()}
    res["on_classes"] = {k: {"n": len(v["nets"]), "width": v["width"], "clearances": v["clearances"]} for k, v in co.items()}
    narrow = [k for k, v in co.items() if v["width"] == 200]
    wide = [k for k, v in co.items() if v["width"] == 500]
    narrow_nets = {n for k in narrow for n in co[k]["nets"]}
    wide_nets = {n for k in wide for n in co[k]["nets"]}
    stored_nets = {n for v in cs.values() for n in v["nets"]}
    sc = {c for v in cs.values() for c in v["clearances"]}
    res["checks"] = {
        "narrow_nets_are_the_33": narrow_nets == nets,
        "other_56_in_width_500": wide_nets == stored_nets - nets and len(wide_nets) == 56,
        "narrow_clearances_are_stored": all(set(co[k]["clearances"]) <= sc for k in narrow),
        "n_stored_nets": len(stored_nets)}
    a, b = strip_classes(norm(stored)).splitlines(), strip_classes(norm(t_on)).splitlines()
    diff = [x for x in difflib.unified_diff(a, b, lineterm="", n=0) if not x.startswith(("---", "+++", "@@")) and x[1:].strip()]  # whitespace-only lines: the 2nd class block's indent
    res["outside_class_blocks_diff_lines"] = len(diff)
    res["outside_class_blocks_diff_head"] = diff[:12]
    res["PASS"] = (res["off_rebuild_equals_stored"] and all(v for k, v in res["checks"].items() if k != "n_stored_nets")
                   and not diff)
    (OUT / "input_control.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("PASS", "off_rebuild_equals_stored", "checks", "outside_class_blocks_diff_lines")}))


# ---- baseline + count control (1e, 1f) ----
def counts():
    run1 = json.loads((RUN1 / "routed_drc.json").read_text())
    ctrl = {}
    for k, d in STORED.items():
        ctrl[k] = count(json.loads((d / "routed_drc.json").read_text()), run1)
    syn = count(synthetic(run1), run1)
    ctrl["synthetic_first19_nets_removed"] = syn
    ok = all(v["closed_strict"] == 0 for k, v in ctrl.items() if k != "synthetic_first19_nets_removed") and syn["closed_strict"] >= 19
    ctrl["PASS"] = ok
    (OUT / "count_control.json").write_text(json.dumps(ctrl, indent=1))
    rows = [json.loads(x) for x in (RUN1.parent / "rows.jsonl").read_text().splitlines() if BOARD in x]
    t = rows[0]["tiers"]
    base = {"open": t["detail"]["unconnected_legal"], "T0": t["T0_integrity_ok"], "T1_shorts": t["T1_shorts"],
            "T3_drc_errors": t["T3_drc_errors"], "T2": t["T2_legal_completion"], "types": count(run1, run1)["types"],
            "n_violations": len(run1["violations"]), "n_unconnected": len(run1["unconnected_items"])}
    base["asserted"] = base["open"] == 49 and set(base["types"]) == BASE_TYPES
    (OUT / "baseline.json").write_text(json.dumps(base, indent=1))
    print(json.dumps({"count_control_PASS": ok, "strict": {k: v["closed_strict"] for k, v in ctrl.items() if k != "PASS"},
                      "baseline": {k: base[k] for k in ("open", "T0", "T1_shorts", "T3_drc_errors", "T2", "asserted")}}))


# ---- STEP 2 ----
def gate() -> str | None:
    if not (JOB / "exit_code").exists():
        return "job has no exit_code file"
    for d in Path("runs/jobs").iterdir():
        if d.is_dir() and (d / "pid").exists() and not (d / "exit_code").exists():
            return f"{d.name} has a pid file and no exit_code"
    return None


def route():
    g = gate()
    if g:
        print(json.dumps({"word": "NOT MEASURED", "gate": g}))
        return
    ctl = json.loads((OUT / "input_control.json").read_text())
    cc = json.loads((OUT / "count_control.json").read_text())
    base = json.loads((OUT / "baseline.json").read_text())
    if not (ctl["PASS"] and cc["PASS"] and base["asserted"]):
        print(json.dumps({"word": "NOT MEASURED", "why": "control 1c, 1e or baseline did not pass"}))
        return
    placed, routed = ON / "placed.kicad_pcb", ON / "routed.kicad_pcb"
    log = open(ON / "router.log", "w")
    if STEP3 and float(Path("/proc/loadavg").read_text().split()[0]) >= 8:
        print(json.dumps({"word": "NOT RUN", "why": "load >= 8"}))
        return
    up0 = Path("/proc/loadavg").read_text().strip()
    t0 = time.monotonic()
    p = subprocess.Popen(["uv", "run", "python", "-m", "router.fr_keepout", str(placed), str(routed), "300", "0"],
                         stdout=log, stderr=subprocess.STDOUT)
    try:
        p.wait(timeout=340)
    except subprocess.TimeoutExpired:
        p.kill()
    wall = round(time.monotonic() - t0, 1)
    res = {"wall_s": wall, "rc": p.returncode, "loadavg_before": up0, "loadavg_after": Path("/proc/loadavg").read_text().strip()}
    if not routed.exists() or p.returncode != 0:
        res["word"] = "NOT MEASURED"
        res["why"] = "the route did not finish"
        RESULT.write_text(json.dumps(res, indent=1))
        print(json.dumps(res))
        return
    from eval import drc, metrics
    t = metrics.tiers(str(placed), str(routed))
    res.update(T2=t["T2_legal_completion"], T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T3=t["T3_drc_errors"],
               open=t["detail"].get("unconnected_legal"))
    dest = ON / "routed_drc.json"
    drc.run(routed, rules_from=placed, severity_overrides=metrics.POLICY, keep_json=dest)
    run1 = json.loads((RUN1 / "routed_drc.json").read_text())
    c = count(json.loads(dest.read_text()), run1)
    res["count"] = c
    new_types = sorted(set(c["types"]) - BASE_TYPES)
    res["new_types"] = new_types
    # DSN classes of both router inputs (the first pass and the p2 pass), as stored in fr-work
    fw = ON / "fr-work"
    res["fr_work_inputs"] = {}
    for f in sorted(fw.glob("*.dsn")):
        cl = classes(f.read_text())
        res["fr_work_inputs"][f.name] = {k: {"n": len(v["nets"]), "width": v["width"]} for k, v in cl.items()}
    # 2c: widths laid on the 33 nets
    res["widths"] = widths(routed, {e["net"] for e in listed()})
    ok = (c["closed_strict"] >= 19 and not new_types and res["T0"] and res["T1"] <= base["T1_shorts"]
          and res["T3"] <= base["T3_drc_errors"] and c["open"] <= 39)
    res["word"] = "SCREEN-PASS" if ok else "SCREEN-NULL"
    RESULT.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("word", "T2", "open", "T0", "T1", "T3", "new_types", "wall_s")}
                     | {"closed_strict": c["closed_strict"], "closed_loose": c["closed_loose"]}))


def widths(routed: Path, nets: set[str]) -> dict:
    txt = routed.read_text()
    netnames = dict(re.findall(r'\(net (\d+) "([^"]*)"\)', txt))
    on_nets, allw, cnt = {}, {}, {}
    for m in re.finditer(r"\(segment\b.*?\(uuid [^)]*\)", txt, re.S):
        s = m.group(0)
        w = re.search(r"\(width ([\d.]+)\)", s)
        n = re.search(r"\(net (\d+)\)", s)
        if not (w and n):
            continue
        ww = float(w.group(1))
        allw[ww] = allw.get(ww, 0) + 1
        if netnames.get(n.group(1)) in nets:
            cnt[ww] = cnt.get(ww, 0) + 1
    return {"on_33_nets_segments_by_width": cnt, "board_smallest": min(allw) if allw else None, "board_by_width": allw}


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "prepare":
        prepare()
    elif cmd == "control":
        control()
    elif cmd == "counts":
        counts()
    elif cmd == "count":
        run1 = json.loads((RUN1 / "routed_drc.json").read_text())
        print(json.dumps(count(json.loads(Path(argv[2]).read_text()), run1)))
    elif cmd == "route":
        route()
    elif cmd.startswith("dw-"):  # pcb-vbyw: designer's own width, see screen_width_riser_dw.py
        import screen_width_riser_dw as dw
        {"dw-prepare": lambda: dw.prepare(), "dw-control": lambda: dw.control(argv[2]),
         "dw-route": lambda: dw.route(argv[2])}[cmd]()
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)
