"""pcb-cn0 (informational, NO routing): one row per open connection of the 7 incomplete place-v1 boards under
placement-v4, from stored files; geometry of the same pad ends in placement-v4's and the human placement.

usage: uv run python scripts/place_open_diag.py   -> one JSON summary; rows in runs/builder/place-open-diag/table.tsv
Board files are opened from copies under runs/builder/place-open-diag/copy/ (KiCad 9.0.8 only).
"""
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parent.parent
KICAD_PYTHON, KICAD_VERSION = "/usr/bin/python3", "9.0.8"
RUN = R / "runs/eval/placement-v4-place-v1-p1/place-v1"
REF = R / "runs/eval/place-v1-reference-v21-e6/place-v1"
OUT = R / "runs/builder/place-open-diag"
BOARDS = ["1-Wire-Wing-pcb_1-Wire_Wing", "74Logic_SA_ADC_SA-ADC", "RX5808_diversityModule",
          "a123-battery-integration_BCM", "cat-trainer_teensy_base_pcb", "motor-3xdrv8833-hw_ver1",
          "rgb-led_rgb-led-v2"]
FAR = 30.0  # seconds: G4 vs G5

_GEO = r"""
import json, sys, pcbnew
assert pcbnew.Version().split("+")[0] == sys.argv[1]
b = pcbnew.LoadBoard(sys.argv[2])
nets = set(json.load(open(sys.argv[3])))
NM = 1e6
edges = [d.GetEffectiveShape() for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
cu = [l for l in range(0, 64) if pcbnew.IsCopperLayer(l)]
allp = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        ls = [l for l in cu if p.GetLayerSet().Contains(l)]
        allp.append((fp, p, ls))
out = {}
for fp, p, ls in allp:
    net = p.GetNetname()
    if net not in nets:
        continue
    best, who = None, None
    for fp2, q, ls2 in allp:
        if q is p or q.GetNetname() == net or fp2 is fp and False:
            continue
        for l in ls:
            if l in ls2:
                d = p.GetEffectiveShape(l).GetClearance(q.GetEffectiveShape(l)) / NM
                if best is None or d < best:
                    best, who = d, "%s.%s" % (fp2.GetReference(), q.GetNumber())
    eg = None
    if edges and ls:
        eg = min(p.GetEffectiveShape(ls[0]).GetClearance(e) for e in edges) / NM
    pos, fpos = p.GetPosition(), fp.GetPosition()
    out["%s.%s" % (fp.GetReference(), p.GetNumber())] = {
        "net": net, "x": pos.x / NM, "y": pos.y / NM, "part_x": fpos.x / NM, "part_y": fpos.y / NM,
        "side": "B" if fp.IsFlipped() else "F", "gap_pad": best, "gap_pad_to": who, "gap_edge": eg}
print(json.dumps(out))
"""

_PAD = re.compile(r"^Pad (\S+) \[(.*)\] of (\S+) on (\S+)$")
_TRK = re.compile(r"^(Track|Via|Zone)\b.*?\[(.*?)\]")


def parse_end(it):
    """one drc item -> dict(kind, net, ref_pad, layer, x, y)"""
    d, pos = it.get("description", ""), it.get("pos", {})
    m = _PAD.match(d)
    if m:
        return {"kind": "pad", "net": m.group(2), "ref_pad": "%s.%s" % (m.group(3), m.group(1)),
                "layer": m.group(4), "x": pos.get("x"), "y": pos.get("y")}
    m = _TRK.match(d)
    lay = re.search(r" on (\S+?)(,|$)", d)
    return {"kind": "track", "net": m.group(2) if m else "", "ref_pad": "track",
            "layer": lay.group(1) if lay else "", "x": pos.get("x"), "y": pos.get("y"), "what": d[:40]}


def build_rows(board, drc, log):
    """unconnected_items + router.log dict -> one row per open connection (log's own fields only)."""
    fr = log.get("fr_final", {})
    fb = log.get("fallback", {})
    batches = fb.get("batches", [])
    rows = []
    for it in drc.get("unconnected_items", []):
        ends = [parse_end(e) for e in it.get("items", [])][:2]
        while len(ends) < 2:
            ends.append({"kind": "none", "net": "", "ref_pad": "-", "layer": "", "x": None, "y": None})
        a, b = ends
        net = a["net"] or b["net"]
        kinds = "-".join(sorted((a["kind"], b["kind"])))
        dist = None
        if None not in (a["x"], a["y"], b["x"], b["y"]):
            dist = round(math.hypot(a["x"] - b["x"], a["y"] - b["y"]), 3)
        tried = any(net in x.get("nets", []) for x in batches)
        acc = any(net in x.get("nets", []) and x.get("accepted", 0) for x in batches)
        rows.append({
            "board": board, "net": net, "kinds": kinds,
            "a": a, "b": b, "dist_mm": dist,
            "fr_unrouted": fr.get("unrouted"), "legalize_deleted": log.get("legalize", {}).get("deleted"),
            "starved_deleted": log.get("starved", {}).get("deleted"),
            "fallback_tried": tried, "fallback_accepted": acc,
            "left_s": fb.get("end_left_s"), "total_s": log.get("total_s")})
    return rows


def need_gap(clearance, width):
    """smallest gap a track needs between two copper objects: 2 x clearance + track width"""
    return 2 * clearance + width


def clusters(row):
    """row with geometry fields -> list of G names. G1..G3 may co-occur; G4/G5 only when none of G1..G3."""
    g = []
    c = row.get("need_mm")
    for end in ("g_a", "g_b"):
        e = row.get(end)
        if not e or c is None:
            continue
        h = e.get("human") or {}
        bad = lambda s: any(s.get(k) is not None and s[k] < c for k in ("gap_pad", "gap_edge"))
        if e.get("v4") and bad(e["v4"]) and not bad(h):
            g.append("G1")
            break
    pd = row.get("part_dist") or {}
    if pd.get("v4") is not None and pd.get("human") is not None and pd["v4"] > 2 * pd["human"]:
        g.append("G2")
    sd = row.get("same_side") or {}
    if sd.get("v4") is False and sd.get("human") is True:
        g.append("G3")
    if not g:
        left = row.get("left_s")
        if row.get("fr_unrouted") and left is not None:
            g.append("G4" if left > FAR else "G5")
    return g or ["REST"]


def _geo(pcb, nets, tag):
    d = OUT / "copy" / tag
    d.mkdir(parents=True, exist_ok=True)
    cp = d / "placed.kicad_pcb"
    shutil.copy(pcb, cp)
    nf = d / "nets.json"
    nf.write_text(json.dumps(sorted(nets)))
    p = subprocess.run([KICAD_PYTHON, "-c", _GEO, KICAD_VERSION, str(cp), str(nf)],
                       capture_output=True, text=True, timeout=600)
    lines = [x for x in p.stdout.splitlines() if x.startswith("{")]
    if not lines:
        raise RuntimeError("pcbnew failed on %s: %s" % (tag, p.stderr[-300:]))
    return json.loads(lines[-1])


def _net_need(board_dir):
    """Default netclass clearance and track width from routed.kicad_pro; falls back to router.log minima."""
    pro = json.load(open(board_dir / "routed.kicad_pro"))
    for c in pro.get("net_settings", {}).get("classes", []):
        if c.get("name") == "Default":
            return c.get("clearance", 0.0), c.get("track_width", 0.0), "netclass Default (routed.kicad_pro)"
    m = json.loads(open(board_dir / "router.log").read().strip().splitlines()[-1]).get("minima", {})
    return m.get("min_clearance", 0.0), m.get("min_track_width", 0.0), "router.log minima"


def _nearest_pad(geo, net, x, y, exclude):
    best = None
    for k, v in geo.items():
        if v["net"] != net or k == exclude:
            continue
        d = math.hypot(v["x"] - x, v["y"] - y)
        if best is None or d < best[0]:
            best = (d, k)
    return best[1] if best else None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows_all, notes = [], []
    meta = {}
    for ln in open(RUN / "rows.jsonl"):
        r = json.loads(ln)
        meta[r["board"]] = r
    for b in BOARDS:
        bd = RUN / b
        try:
            drc = json.load(open(bd / "routed_drc.json"))
            log = json.loads(open(bd / "router.log").read().strip().splitlines()[-1])
            rows = build_rows(b, drc, log)
        except Exception as e:  # missing files: name the board, go on
            notes.append("%s: %s" % (b, e))
            continue
        exp = meta[b]["tiers"]["detail"]["unconnected_legal"]
        if exp != len(rows):
            notes.append("%s: unconnected_legal %s vs %s drc items" % (b, exp, len(rows)))
        clr, wid, src = _net_need(bd)
        nets = {r["net"] for r in rows}
        try:
            v4 = _geo(bd / "place" / "placed.kicad_pcb" if (bd / "place/placed.kicad_pcb").exists()
                      else bd / "placed.kicad_pcb", nets, b + "-v4")
            hu = _geo(REF / b / "placed.kicad_pcb", nets, b + "-human")
        except Exception as e:
            notes.append("%s: geometry %s" % (b, e))
            v4 = hu = {}
        for r in rows:
            r["need_mm"], r["need_src"] = round(need_gap(clr, wid), 3), src
            prox = {}
            for tag in ("a", "b"):
                e = r[tag]
                if e["kind"] == "pad":
                    r["g_" + tag] = {"v4": v4.get(e["ref_pad"]), "human": hu.get(e["ref_pad"])}
                    prox[tag] = e["ref_pad"]
                else:
                    r["g_" + tag] = None
                    other = r["b" if tag == "a" else "a"]
                    if other["kind"] == "pad" and e["x"] is not None:
                        prox[tag] = _nearest_pad(v4, r["net"], e["x"], e["y"], other["ref_pad"])
                    else:
                        prox[tag] = None
            r["prox"] = prox
            pa, pb = prox.get("a"), prox.get("b")
            pdist, same = {}, {}
            for nm, g in (("v4", v4), ("human", hu)):
                if pa and pb and pa in g and pb in g:
                    pdist[nm] = round(math.hypot(g[pa]["part_x"] - g[pb]["part_x"],
                                                 g[pa]["part_y"] - g[pb]["part_y"]), 3)
                    same[nm] = g[pa]["side"] == g[pb]["side"]
            r["part_dist"], r["same_side"] = pdist, same
            r["clusters"] = clusters(r)
        rows_all += rows
    write_table(rows_all)
    json.dump(rows_all, open(OUT / "rows.json", "w"))
    summary(rows_all, notes)


def _g(r, tag, which, k):
    g = r.get("g_" + tag)
    if not g or not g.get(which):
        return ""
    v = g[which].get(k)
    return "" if v is None else (round(v, 3) if isinstance(v, float) else v)


def write_table(rows):
    cols = ["board", "net", "kinds", "end_a", "end_b", "dist_mm", "fr_unrouted", "legalize_deleted",
            "starved_deleted", "fallback_tried", "fallback_accepted", "left_s", "total_s", "need_mm",
            "a_gap_pad_v4", "a_gap_pad_hum", "a_gap_edge_v4", "a_gap_edge_hum",
            "b_gap_pad_v4", "b_gap_pad_hum", "b_gap_edge_v4", "b_gap_edge_hum",
            "prox_a", "prox_b", "part_dist_v4", "part_dist_hum", "same_side_v4", "same_side_hum", "clusters"]
    with open(OUT / "table.tsv", "w") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            def end(e):
                return "%s %s (%.2f,%.2f)" % (e["ref_pad"], e["layer"], e["x"] or 0, e["y"] or 0)
            v = [r["board"], r["net"], r["kinds"], end(r["a"]), end(r["b"]), r["dist_mm"], r["fr_unrouted"],
                 r["legalize_deleted"], r["starved_deleted"], r["fallback_tried"], r["fallback_accepted"],
                 r["left_s"], r["total_s"], r["need_mm"]]
            for t in ("a", "b"):
                v += [_g(r, t, "v4", "gap_pad"), _g(r, t, "human", "gap_pad"),
                      _g(r, t, "v4", "gap_edge"), _g(r, t, "human", "gap_edge")]
            v += [r["prox"].get("a") or "-", r["prox"].get("b") or "-", r["part_dist"].get("v4", ""),
                  r["part_dist"].get("human", ""), r["same_side"].get("v4", ""), r["same_side"].get("human", ""),
                  ",".join(r["clusters"])]
            f.write("\t".join("" if x is None else str(x) for x in v) + "\n")


def summary(rows, notes):
    names = ["G1", "G2", "G3", "G4", "G5", "REST"]
    out = {"rows": len(rows), "notes": notes, "need_src": sorted({r["need_src"] for r in rows}),
           "need_mm": sorted({r["need_mm"] for r in rows})}
    for nm in names:
        sel = [r for r in rows if nm in r["clusters"]]
        nomo = [r for r in sel if not r["board"].startswith("motor")]
        out[nm] = {"conn": len(sel), "conn_no_motor": len(nomo),
                   "boards": sorted({r["board"][:12] for r in sel}),
                   "kinds": sorted({r["kinds"] for r in sel}) if nm == "REST" else None}
    out["in_two_of_G1_G3"] = sum(1 for r in rows if len([g for g in r["clusters"] if g in ("G1", "G2", "G3")]) > 1)
    out["G4_on_boards_with_deleted"] = sum(1 for r in rows if "G4" in r["clusters"] and
                                           ((r["legalize_deleted"] or 0) + (r["starved_deleted"] or 0)) > 0)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
