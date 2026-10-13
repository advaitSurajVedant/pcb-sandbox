"""pcb-g8c6 [measure]: open connections whose pad cannot be left at the netclass
track width but can at the board minimum. Stored files only; no routing.
Usage: measure_escape_width.py            (writes runs/builder/escape-width/*)
All numbers are informational."""
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "runs/builder/escape-width")
INPUTS = {
    "A": "runs/eval/joint-search-v2-place-v2-e7-r1/place-v2",
    "A2": "runs/eval/placement-v4-place-v2-e7-r1/place-v2",
}
PAD_RE = re.compile(r"Pad (\S+) \[(.*)\] of (\S+) on (\S+)")
PTH_RE = re.compile(r"PTH pad (\S+) \[(.*)\] of (\S+)")
EPS = 0.001


def parse_end(desc, reading="L"):
    """(num, net, ref) of a pad end, else None. Reading L: only "Pad .. on LAYER"
    (a PTH end is OTHER-END). Reading P: a "PTH pad .." end is a pad end too."""
    m = PAD_RE.match(desc)
    if m:
        return m.group(1), m.group(2), m.group(3)
    if reading == "P":
        m = PTH_RE.match(desc)
        if m:
            return m.group(1), m.group(2), m.group(3)
    return None


# ---- pure rules (tested in tests/test_escape_width.py) ----
def gap(d, m_nb, w):
    """Copper gap between a track of width w centred on pad p and the nearest
    neighbour pad: centre distance - neighbour half-width - track half-width."""
    return d - m_nb / 2.0 - w / 2.0


def blocked(d, m_nb, w, clearance):
    return gap(d, m_nb, w) < clearance - EPS


def classify(w_rule, w_min, ends):
    """ends: list of dicts with keys d, m_nb, c (clearance), or None for an
    end that is not a pad (None -> OTHER-END). A pad without a neighbour has
    d None -> never blocked."""
    if any(e is None for e in ends):
        return "OTHER-END"
    if not (w_rule > w_min + 0.01):
        return "NOT-ESCAPE"

    def bl(e, w):
        return e["d"] is not None and blocked(e["d"], e["m_nb"], w, e["c"])

    if any(bl(e, w_rule) for e in ends) and not any(bl(e, w_min) for e in ends):
        return "ESCAPE"
    return "NOT-ESCAPE"


# ---- DSN ----
def sexpr(text):
    toks = re.findall(r'\(|\)|"[^"]*"|[^\s()]+', text)
    pos = 0

    def rd():
        nonlocal pos
        out = []
        while pos < len(toks):
            t = toks[pos]
            pos += 1
            if t == "(":
                out.append(rd())
            elif t == ")":
                return out
            else:
                out.append(t.strip('"'))
        return out

    return rd()


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def dsn_classes(path):
    tree = sexpr(open(path, errors="replace").read())
    pcb = tree[0]
    res = find(pcb, "unit") or find(pcb, "resolution")
    div = 1.0  # values are in the (unit ..) of the file; resolution only sets precision
    scale = 0.001
    if res:
        scale = {"um": 0.001, "mm": 1.0, "mil": 0.0254}.get(res[0][1], 0.001)
    net_class = {}
    cls_rule = {}
    for net in find(find(pcb, "network")[0], "class"):
        name = net[1]
        names = [x for x in net[2:] if isinstance(x, str)]
        rule = find(net, "rule")
        w = c = None
        if rule:
            wl = find(rule[0], "width")
            cl = find(rule[0], "clearance")
            w = float(wl[0][1]) / div * scale if wl else None
            c = float(cl[0][1]) / div * scale if cl else None
        cls_rule[name] = (w, c)
        for n in names:
            net_class[n] = name
    return net_class, cls_rule


def pro_info(path):
    d = json.load(open(path))
    wmin = d["board"]["design_settings"]["rules"].get("min_track_width") or 0
    cls = {c["name"]: (c.get("track_width"), c.get("clearance")) for c in d["net_settings"]["classes"]}
    return wmin, cls


# ---- pads ----
def board_pads(path):
    import pcbnew
    b = pcbnew.LoadBoard(path)
    cu = [l for l in b.GetEnabledLayers().CuStack()]
    fps = {}
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        lst = []
        for p in fp.Pads():
            ls = p.GetLayerSet()
            layers = frozenset(l for l in cu if ls.Contains(l))
            if not layers:
                continue
            s = p.GetSize()
            pos = p.GetPosition()
            lst.append({
                "num": p.GetNumber(),
                "x": pos.x / 1e6, "y": pos.y / 1e6,
                "m": min(s.x, s.y) / 1e6,
                "layers": layers,
            })
        fps[ref] = lst
    return fps


def pad_end(fps, ref, num, c):
    """Ends dict for pad (ref,num): worst (nearest) neighbour over pads of that
    number. Returns None when the pad is not found."""
    cands = [p for p in fps.get(ref, []) if p["num"] == num]
    if not cands:
        return None
    best = None
    for p in cands:
        near = None
        for q in fps[ref]:
            if q is p or not (p["layers"] & q["layers"]):
                continue
            d = math.hypot(p["x"] - q["x"], p["y"] - q["y"])
            if near is None or d < near[0]:
                near = (d, q["m"])
        e = {"d": near[0] if near else None, "m_nb": near[1] if near else 0.0, "c": c}
        if best is None or (e["d"] is not None and (best["d"] is None or e["d"] < best["d"])):
            best = e
    return best


def run_input(key, root, rows_by_board, table, reading="L", spec=None):
    per = {}
    for b in sorted(rows_by_board):
        d = os.path.join(root, b)
        if spec is None:
            dsn = os.path.join(d, "fr-work", "board.dsn")
            drc = os.path.join(d, "routed_drc.json")
            pcb = os.path.join(d, "placed.kicad_pcb")
            pro = os.path.join(d, "placed.kicad_pro")
        else:
            dsn, drc, pcb, pro = spec(b)
        try:
            net_class, cls_rule = dsn_classes(dsn)
            wmin, pro_cls = pro_info(pro)
            items = json.load(open(drc))["unconnected_items"]
            fps = board_pads(pcb)
        except Exception as ex:  # parse failure: board not measured
            per[b] = {"error": repr(ex)[:120]}
            continue
        req = rows_by_board[b]["tiers"]["detail"]["required"]
        wdef = [w for w, c in cls_rule.values() if w]
        if not wmin:
            wmin = min(wdef) if wdef else 0.0
        diff = []
        for n, (w, c) in cls_rule.items():
            pn = "Default" if n == "kicad_default" else n
            pw = pro_cls.get(pn, (None, None))
            if pw[0] is not None and w is not None and abs(pw[0] - w) > 1e-6:
                diff.append(n)
        cnt = {"ESCAPE": 0, "OTHER-END": 0, "NOT-ESCAPE": 0}
        oe_esc = 0
        for it in items:
            parts = it["items"]
            ends, desc, ws, cs, nets = [], [], [], [], []
            for p in parts[:2]:
                m = parse_end(p["description"], reading)
                if not m:
                    ends.append(None)
                    desc.append(p["description"][:40])
                    continue
                num, net, ref = m
                cname = net_class.get(net, "kicad_default")
                w, c = cls_rule.get(cname, (None, None))
                w = w if w is not None else min(wdef or [0.0])
                c = c if c is not None else 0.0
                ws.append(w)
                cs.append(c)
                nets.append(net)
                ends.append((ref, num, c))
                desc.append(f"{ref}.{num}")
            w_rule = max(ws) if ws else 0.0
            ee = [None if e is None else pad_end(fps, e[0], e[1], e[2]) for e in ends]
            ee = [x if x is not None else None for x in ee]
            cls = classify(w_rule, wmin, ee)

            def g(e, w):
                return "" if e is None or e["d"] is None else f"{gap(e['d'], e['m_nb'], w):.4f}"
            cnt[cls] += 1
            if cls == "OTHER-END" and classify(w_rule, wmin, [e for e in ee if e is not None] or [{"d": None, "m_nb": 0, "c": 0}]) == "ESCAPE":
                oe_esc += 1
            table.append("\t".join([
                key, b, nets[0] if nets else "", desc[0] if desc else "", desc[1] if len(desc) > 1 else "",
                f"{w_rule:.4f}", f"{max(cs) if cs else 0:.4f}", f"{wmin:.4f}",
                ",".join(g(e, w_rule) for e in ee), ",".join(g(e, wmin) for e in ee), cls]))
        u1 = sum(1 for it in items if any(" of U1 " in p["description"] for p in it["items"][:2]))
        per[b] = {"open": len(items), "required": req, "ESCAPE": cnt["ESCAPE"],
                  "OTHER-END": cnt["OTHER-END"], "other_end_pad_would_escape": oe_esc, "reach": cnt["ESCAPE"] / req if req else 0.0,
                  "w_min": wmin, "w_rule_max": max(wdef) if wdef else None,
                  "class_width_differs_from_pro": diff, "open_on_U1": u1}
    return per


def main():
    os.makedirs(OUT, exist_ok=True)
    summary = {"label": "informational", "inputs": {}}
    table = ["input\tboard\tnet\tend1\tend2\tW_rule\tC_rule\tW_min\tgaps_at_W_rule\tgaps_at_W_min\tclass"]
    for key, rel in INPUTS.items():
        root = os.path.join(ROOT, rel)
        rows = {}
        for ln in open(os.path.join(root, "rows.jsonl")):
            r = json.loads(ln)
            rows[r["board"]] = r
        per = run_input(key, root, rows, table)
        ok = {b: v for b, v in per.items() if "error" not in v}
        R = sum(v["reach"] for v in ok.values()) / len(rows)
        summary["inputs"][key] = {"boards": len(rows), "parsed": len(ok), "R": R,
                                  "boards_ge10_escape": [b for b, v in ok.items() if v["ESCAPE"] >= 10],
                                  "per_board": per}
    a = summary["inputs"]["A"]
    ctl = a["per_board"].get("newer-motor-controllers_stm32f407riser", {})
    k = a["per_board"].get("kitspace_120-channel-test-board", {})
    control = {"riser_open_49": ctl.get("open") == 49, "riser_u1_43": ctl.get("open_on_U1") == 43,
               "riser_w_rule_0.5_wmin_0.2": ctl.get("w_rule_max") == 0.5 and abs(ctl.get("w_min", 0) - 0.2) < 1e-9,
               "kitspace_escape_0": k.get("ESCAPE") == 0 and k.get("w_rule_max") == k.get("w_min")}
    summary["control"] = control
    R = a["R"]
    if not all(control.values()) or a["parsed"] < 33:
        word = "NOT MEASURED"
    else:
        word = "WIDTH-REACH" if R >= .010 else "WIDTH-SMALL" if R >= .005 else "NO-WIDTH-REACH"
    summary["word"] = word
    summary["input_B"] = "NOT MEASURED: 56 of 56 boards have input files but no routed_drc.json or unconnected list is stored, and no DRC run is allowed while a scoring job is live"
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    open(os.path.join(OUT, "table.tsv"), "w").write("\n".join(table) + "\n")
    print(json.dumps({"word": word, "R_A": R, "R_A2": summary["inputs"]["A2"]["R"], "control": control,
                      "parsed": a["parsed"], "ge10": a["boards_ge10_escape"]}))


# ---- pcb-7a12: both suites, reading flag, input B through one DRC call ----
OUT7 = os.path.join(ROOT, "runs/builder/width-reach")
B_ROOT = "runs/eval/fr-keepout@v23-e7/dev-v2"


def drc_unconnected(board_dir, b, stats):
    import time
    sys.path.insert(0, ROOT)
    from eval import drc, metrics
    out = os.path.join(OUT7, "drc", b + ".json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if not os.path.exists(out):
        t = time.time()
        drc.run(os.path.join(board_dir, "routed.kicad_pcb"), rules_from=os.path.join(board_dir, "input.kicad_pcb"),
                severity_overrides=metrics.POLICY, keep_json=out)
        stats["runs"] += 1
        stats["secs"] += time.time() - t
    return out


def word_of(R):
    return "WIDTH-REACH" if R >= .010 else "WIDTH-SMALL" if R >= .005 else "NO-WIDTH-REACH"


def _t2(row):
    return row["tiers"]["T2_legal_completion"]


def main7(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--reading", default="L", choices=["L", "P"])
    ap.add_argument("--suite", default="both", choices=["A", "B", "both"])
    ap.add_argument("--out", default=OUT7)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    res = {}
    table = ["input\tboard\tnet\tend1\tend2\tW_rule\tC_rule\tW_min\tgaps_at_W_rule\tgaps_at_W_min\tclass"]
    if a.suite in ("A", "both"):
        root = os.path.join(ROOT, INPUTS["A"])
        rows = {}
        for ln in open(os.path.join(root, "rows.jsonl")):
            r = json.loads(ln)
            rows[r["board"]] = r
        per = run_input("A", root, rows, table, a.reading)
        ok = {b: v for b, v in per.items() if "error" not in v}
        res["A"] = {"boards": len(rows), "parsed": len(ok), "R": sum(v["reach"] for v in ok.values()) / len(rows),
                    "ESCAPE_total": sum(v["ESCAPE"] for v in ok.values()), "per_board": per}
    if a.suite in ("B", "both"):
        root = os.path.join(ROOT, B_ROOT)
        rows = {}
        for ln in open(os.path.join(root, "results.jsonl")):
            r = json.loads(ln)
            rows[r["board"]] = r
        stats = {"runs": 0, "secs": 0.0}
        empty = os.path.join(a.out, "empty_drc.json")
        json.dump({"unconnected_items": []}, open(empty, "w"))

        def spec(b):
            d = os.path.join(root, b, "s0")
            t2 = _t2(rows[b])
            dj = empty if (t2 is None or t2 >= 1) else drc_unconnected(d, b, stats)
            return (os.path.join(d, "fr-work", "board.dsn"), dj,
                    os.path.join(d, "input.kicad_pcb"), os.path.join(d, "input.kicad_pro"))
        per = run_input("B", root, rows, table, a.reading, spec)
        mism = []
        for b, v in per.items():
            t2 = _t2(rows[b])
            if "error" in v or t2 is None or t2 >= 1:
                continue
            n = rows[b]["tiers"]["detail"].get("unconnected_legal")
            if n is None or n != v["open"]:
                mism.append([b, v["open"], n])
        ok = {b: v for b, v in per.items() if "error" not in v}
        res["B"] = {"boards": len(rows), "parsed": len(ok), "R": sum(v["reach"] for v in ok.values()) / len(rows),
                    "ESCAPE_total": sum(v["ESCAPE"] for v in ok.values()), "drc_stats": stats,
                    "drc_mismatch": mism, "per_board": per}
    json.dump({"label": "informational", "reading": a.reading, "inputs": res},
              open(os.path.join(a.out, f"raw_{a.reading}.json"), "w"), indent=1)
    open(os.path.join(a.out, f"table2_{a.reading}.tsv"), "w").write("\n".join(table) + "\n")
    print(json.dumps({k: {"R": round(v["R"], 5), "ESC": v["ESCAPE_total"], "parsed": v["parsed"]}
                      for k, v in res.items()}))


if __name__ == "__main__":
    if "--g8c6" in sys.argv:  # the pcb-g8c6 behaviour (writes runs/builder/escape-width)
        sys.exit(main())
    sys.exit(main7())
