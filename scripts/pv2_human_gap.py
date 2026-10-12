"""pcb-d3m7 [measure]: is the human placement's routing advantage on place-v2 sitting on parts that violate P0?
Stored boards only: P0 check and KiCad DRC (unconnected items). No routing, no placer. Informational.

usage (repo root): python3 scripts/pv2_human_gap.py            -> runs/builder/pv2-human-gap/{table.tsv,nets.tsv,summary.json,README.md}
Pure functions (tested in tests/test_pv2_human_gap.py): board_class, word, share, gap_sets, violation_parts.
"""
import csv
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "runs/builder"
OUT = B / "pv2-human-gap"
GAP = ROOT / "runs/lead/plan-034952/gap.tsv"
PL = B / "pl"
THE_FOUR = ["NavigationThing_NavigationThing", "VariableGainAmplifier_AnalogFrontEnd",
            "Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M", "fan_controller_fan_controller"]
AREA_TOL = 0.001  # mm2; the scorer's eval.placement.AREA_TOL_MM2 (checked in measure())
TYPES = ["overlap", "outside_area", "keepout", "other"]


# ---------------------------------------------------------------- pure rules (tested)

def share(nets, v_parts, net_parts):
    """Share of nets that have a pad on a part in v_parts. None when nets is empty."""
    nets = list(nets)
    if not nets:
        return None
    v = set(v_parts)
    return sum(1 for n in nets if v & set(net_parts.get(n, ()))) / len(nets)


def board_class(p0_pass, n_g, n_v, g, c):
    """LEGAL-ROOM / ILLEGAL-ROOM / UNREAD, fixed before the data.
    UNREAD when G is empty or the check names no part for a failing board (these two come first)."""
    if n_g == 0 or g is None:
        return "UNREAD"
    if not p0_pass and n_v == 0:
        return "UNREAD"
    if p0_pass or g < 0.5:
        return "LEGAL-ROOM"
    if c is not None and g - c >= 0.2:
        return "ILLEGAL-ROOM"
    return "UNREAD"


def word(rows):
    """rows: [{board, cls, left_worth, four: bool}]. REACHABLE / NOT-REACHABLE / UNSETTLED."""
    L = sum(r["left_worth"] for r in rows if r["cls"] == "LEGAL-ROOM")
    U = sum(r["left_worth"] for r in rows if r["cls"] == "UNREAD")
    four = [r for r in rows if r["four"]]
    n_legal = sum(1 for r in four if r["cls"] == "LEGAL-ROOM")
    n_legal_or_unread = sum(1 for r in four if r["cls"] in ("LEGAL-ROOM", "UNREAD"))
    if L >= 0.010 - 1e-12 or n_legal >= 2:
        return "REACHABLE"
    if L + U < 0.010 - 1e-12 and n_legal_or_unread <= 1:
        return "NOT-REACHABLE"
    return "UNSETTLED"


def gap_sets(unc_v4, unc_h, net_parts):
    """G = nets unconnected in v4 route and not in human route; C = nets on >= 2 parts, unconnected in neither."""
    g = sorted(set(unc_v4) - set(unc_h))
    c = sorted(n for n, ps in net_parts.items() if len(set(ps)) >= 2 and n and n not in unc_v4 and n not in unc_h)
    return g, c


def item_net(desc):
    m = re.search(r"\[(.*)\]", desc)
    return m.group(1) if m else None


def unconnected_nets(report):
    """(count of unconnected items, set of nets named by them) from a kicad-cli DRC report."""
    its = report.get("unconnected_items") or []
    nets = set()
    for u in its:
        for i in u.get("items") or []:
            n = item_net(i.get("description", ""))
            if n:
                nets.add(n)
    return len(its), nets


def violation_parts(p0, free_uuid_ref):
    """Free parts named by a P0 result -> {ref: {types: set, max_mm2: float|None}}.
    p0 = eval.placement.check() output. free_uuid_ref = {uuid: ref} of the free parts."""
    out = {}

    def add(ref, t, mm2=None):
        e = out.setdefault(ref, {"types": set(), "max_mm2": None})
        e["types"].add(t)
        if mm2 is not None and (e["max_mm2"] is None or mm2 > e["max_mm2"]):
            e["max_mm2"] = mm2
    geo = p0.get("geometry") or {}
    for r in geo.get("parts") or []:
        if r.get("outside_mm2") is not None and r["outside_mm2"] > AREA_TOL and r["uuid"] in free_uuid_ref:
            add(r["ref"], "outside_area", r["outside_mm2"])
        if r.get("keepouts") and r["uuid"] in free_uuid_ref:
            add(r["ref"], "keepout", max(k["mm2"] for k in r["keepouts"]))
    for q in geo.get("box_overlaps") or []:
        for u, ref in zip(q["uuids"], (q["a"], q["b"])):
            if u in free_uuid_ref:
                add(ref, "overlap", q["mm2"])
    for h in (p0.get("overlap") or {}).get("hits") or []:
        for u in h["uuids"]:
            if u in free_uuid_ref:
                add(free_uuid_ref[u], "overlap")
    return out


# ---------------------------------------------------------------- stored boards

def v4_route(b):
    for p in (B / "pool-v2-route" / b / "wd/routed.kicad_pcb", B / "pool-v2-b6/v4" / b / "wd/routed.kicad_pcb"):
        if p.is_file():
            return p
    return None


def dump_pads(path):
    sys.path.insert(0, str(ROOT))
    from router.place.make_input import KICAD_PYTHON
    import tempfile
    with tempfile.TemporaryDirectory(dir=OUT) as td:
        job, out = Path(td) / "j.json", Path(td) / "o.json"
        job.write_text(json.dumps([{"key": "x", "path": str(path)}]))
        subprocess.run([KICAD_PYTHON, str(ROOT / "scripts/pool_pair_features_dump.py"), str(job), str(out)],
                       check=True, capture_output=True, timeout=300)
        return json.loads(out.read_text())["x"]


def measure(b, gaprow):
    sys.path.insert(0, str(ROOT))
    from eval import drc, metrics, placement
    inp = PL / b / "input.kicad_pcb"
    fixed = PL / b / "fixed.json"
    hp = B / "pool-ref-route" / b / "r1/wd/placed.kicad_pcb"
    hr = B / "pool-ref-route" / b / "r1/wd/routed.kicad_pcb"
    vr = v4_route(b)
    res = {"board": b}
    if not (hr.is_file() and vr and inp.is_file()):
        res["error"] = "missing board file"
        return res
    p0 = placement.check(inp, hp, fixed, workdir=str(OUT))
    geo_free = {r["uuid"]: r["ref"] for r in (p0.get("geometry") or {}).get("parts") or []}
    res["p0_pass"] = bool(p0["P0_ok"])
    res["n_free"] = p0.get("free")
    res["reasons"] = p0.get("reasons", [])[:3]
    res["violations"] = {k: {"types": sorted(v["types"]), "max_mm2": v["max_mm2"]}
                         for k, v in violation_parts(p0, geo_free).items()}
    rep = {}
    for tag, path in (("human", hr), ("v4", vr)):
        r = drc.run(path, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
        n, nets = unconnected_nets(r["report"])
        rep[tag] = (n, sorted(nets))
    res["recount_human"], res["unc_human"] = rep["human"]
    res["recount_v4"], res["unc_v4"] = rep["v4"]
    pads = dump_pads(inp)
    np_ = {}
    for p in pads["pads"]:
        if p["net"]:
            np_.setdefault(p["net"], set()).add(p["ref"])
    res["net_parts"] = {k: sorted(v) for k, v in np_.items()}
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    gap = list(csv.DictReader(open(GAP), delimiter="\t"))
    with ThreadPoolExecutor(3) as ex:
        ms = list(ex.map(lambda r: measure(r["board"], r), gap))
    rows, netrows = [], []
    for r, m in zip(gap, ms):
        left = float(r["left_worth"])
        base = {"board": r["board"], "left_worth": left, "four": r["board"] in THE_FOUR}
        if m.get("error"):
            rows.append({**base, "cls": "UNREAD", "error": m["error"]})
            continue
        vparts = set(m["violations"])
        g_nets, c_nets = gap_sets(set(m["unc_v4"]), set(m["unc_human"]), m["net_parts"])
        g, c = share(g_nets, vparts, m["net_parts"]), share(c_nets, vparts, m["net_parts"])
        cls = board_class(m["p0_pass"], len(g_nets), len(vparts), g, c)
        cnt = {t: sum(1 for v in m["violations"].values() if t in v["types"]) for t in TYPES}
        deep = [v["max_mm2"] for v in m["violations"].values() if v["max_mm2"] is not None]
        rows.append({**base, "cls": cls, "conn": r["conn"], "open_human_gap": r["open_human_r1"],
                     "open_human_mine": m["recount_human"], "open_v4_gap": r["open_v4_a"],
                     "open_v4_mine": m["recount_v4"],
                     "recount_differs": "yes" if (str(m["recount_human"]) != r["open_human_r1"]
                                                  or str(m["recount_v4"]) != r["open_v4_a"]) else "no",
                     "human_p0": "pass" if m["p0_pass"] else "fail", "n_free": m["n_free"], "n_V": len(vparts),
                     **{"n_" + t: cnt[t] for t in TYPES}, "deepest_mm2": max(deep) if deep else "",
                     "n_G": len(g_nets), "n_C": len(c_nets), "g": "" if g is None else round(g, 3),
                     "c": "" if c is None else round(c, 3), "search_left": r["search_left"],
                     "human_completes": r["human_completes"]})
        for n in g_nets:
            ps = m["net_parts"].get(n, [])
            netrows.append({"board": r["board"], "net": n, "parts": " ".join(ps),
                            "in_V": " ".join(p for p in ps if p in vparts)})
    cols = ["board", "cls", "human_p0", "conn", "open_human_gap", "open_human_mine", "open_v4_gap", "open_v4_mine",
            "recount_differs", "n_free", "n_V", "n_overlap", "n_outside_area", "n_keepout", "n_other",
            "deepest_mm2", "n_G", "n_C", "g", "c", "search_left", "human_completes", "left_worth", "four", "error"]
    with open(OUT / "table.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", extrasaction="ignore", restval="")
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "nets.tsv", "w", newline="") as f:
        w = csv.DictWriter(f, ["board", "net", "parts", "in_V"], delimiter="\t")
        w.writeheader()
        w.writerows(netrows)
    readable = [r for r in rows if not r.get("error")]
    nofail_named = any(r["human_p0"] == "fail" and r["n_V"] > 0 for r in readable)
    wd = word(rows)
    agg = {k: (sum(1 for r in rows if r["cls"] == k), round(sum(r["left_worth"] for r in rows if r["cls"] == k), 5))
           for k in ("LEGAL-ROOM", "ILLEGAL-ROOM", "UNREAD")}
    four = ", ".join(f"{r['board'].split('_')[0]} {r['cls']}" for r in rows if r["four"])
    if len(readable) < 10 or not nofail_named:
        wd = "NOT MEASURED"
    summ = {"word": wd, "classes": agg, "readable": len(readable), "n_recount_differs":
            sum(1 for r in readable if r["recount_differs"] == "yes"), "four": four}
    json.dump(summ, open(OUT / "summary.json", "w"), indent=1)
    (OUT / "README.md").write_text(
        f"{wd}\nLEGAL-ROOM {agg['LEGAL-ROOM'][0]} (worth {agg['LEGAL-ROOM'][1]}), ILLEGAL-ROOM "
        f"{agg['ILLEGAL-ROOM'][0]} (worth {agg['ILLEGAL-ROOM'][1]}), UNREAD {agg['UNREAD'][0]} "
        f"(worth {agg['UNREAD'][1]}); the four: {four}\n\n"
        "g is an association (a gap net touches a part in a violation), not a proof of cause.\n"
        "Informational; stored boards, no routing. Files: table.tsv, nets.tsv, summary.json.\n"
        "deepest_mm2 is the largest violation AREA in mm2 the check reports (courtyard overlaps from DRC carry none).\n")
    print(json.dumps(summ)[:1500])


if __name__ == "__main__":
    main()
