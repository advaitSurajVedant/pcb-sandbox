"""pcb-5hdy: per net, where designers drew wider copper than the rule set's class (A) or by hand (B). Informational.

Run: uv run python scripts/net_width_table.py
Output: data/features/net_widths/<suite>/<board>.json and data/features/net_widths/summary.json; prints <= 20 lines.
"""
import collections
import fnmatch
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")

OUT = Path("data/features/net_widths")
FIX = Path("runs/fixtures")
DEV = Path("runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs")
PLC = Path("runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r3/place-v2-rs")
MIN_LEN = 5.0
RATIO, ABS_W, TOL = 1.5, 0.3, 0.001
TOKENS = ["GND", "VCC", "VDD", "VIN", "VBAT", "VBUS", "VOUT", "5V", "3V3", "12V", "24V", "MOTOR", "PWR", "POWER", "LED", "BAT", "VSS", "+"]


def nn(name):
    return (name or "").replace("{", "").replace("}", "")


def _s(x):
    return x if isinstance(x, str) else ""


def wmedian(pairs):
    """Length-weighted median of (width, length) pairs; None when empty or zero length."""
    pairs = sorted((w, l) for w, l in pairs if l > 0)
    tot = sum(l for _, l in pairs)
    if not pairs or tot <= 0:
        return None
    acc = 0.0
    for w, l in pairs:
        acc += l
        if acc >= tot / 2 - 1e-12:
            return w


def flag_wide(dw, cw, default_w):
    """None, 'A' (class wider than Default, rule set knows) or 'B' (class = Default) when designer width is wide by design."""
    if dw is None or cw is None:
        return None
    if dw >= RATIO * cw - 1e-9 and dw >= ABS_W - 1e-9:
        return "A" if cw > default_w + TOL else "B"
    return None


def below_class(ow, cw):
    return ow is not None and cw is not None and ow < cw - TOL


def net_class(name, patterns, default="Default"):
    for p in patterns:
        if p["pattern"] == name:
            return p["netclass"]
    for p in patterns:
        if any(c in p["pattern"] for c in "*?[") and fnmatch.fnmatchcase(name, p["pattern"]):
            return p["netclass"]
    return default


def read_board(path):
    """-> (net -> [(width, length)], net -> {pads, area, kinds})."""
    from eval import sexpr as sx

    t = sx.parse_file(path)
    names = {}
    for n in sx.children(t, "net"):
        if len(n) >= 3:
            names[_s(n[1])] = nn(_s(n[2]))
    segs = collections.defaultdict(list)
    for kind in ("segment", "arc"):
        for sg in sx.children(t, kind):
            w, n, a, b = sx.find(sg, "width"), sx.find(sg, "net"), sx.find(sg, "start"), sx.find(sg, "end")
            if w is None or n is None or a is None or b is None:
                continue
            try:
                length = math.hypot(float(a[1]) - float(b[1]), float(a[2]) - float(b[2]))
                segs[names.get(_s(n[1]), nn(_s(n[1])))].append((round(float(w[1]), 4), length))
            except (TypeError, ValueError):
                continue
    pads = collections.defaultdict(lambda: {"pads": 0, "area": 0.0, "kinds": set()})
    for fp in sx.children(t, "footprint") + sx.children(t, "module"):
        ref = ""
        for pr in sx.children(fp, "property"):
            if len(pr) >= 3 and pr[1] == "Reference":
                ref = _s(pr[2])
        if not ref:
            for tx in sx.children(fp, "fp_text"):
                if len(tx) >= 3 and tx[1] == "reference":
                    ref = _s(tx[2])
        kind = re.sub(r"[^A-Za-z]", "", ref)[:2].upper()
        for pd in sx.children(fp, "pad"):
            n, sz = sx.find(pd, "net"), sx.find(pd, "size")
            if n is None:
                continue
            nm = nn(_s(n[2])) if len(n) >= 3 else names.get(_s(n[1]), "")
            if not nm:
                continue
            p = pads[nm]
            p["pads"] += 1
            try:
                p["area"] = max(p["area"], float(sz[1]) * float(sz[2]))
            except (TypeError, ValueError, IndexError):
                pass
            p["kinds"].add(kind)
    return segs, pads


def features(name, pad):
    up = name.upper()
    f = {"tok": any(k in up for k in TOKENS), "gnd": "GND" in up or "VSS" in up, "area": pad["area"], "pads": pad["pads"],
         "heavy": bool(pad["kinds"] & {"J", "P", "F", "L", "Q", "D", "U"}) and bool(pad["kinds"] & {"J", "P", "F", "L", "Q"})}
    return f


def predict_B(f):
    """Hand rule from inputs only: a power-like net name that touches a connector/fuse/inductor/MOSFET and has >= 3 pads."""
    return f["tok"] and f["heavy"] and f["pads"] >= 3


def board_rows(segs_d, segs_o, pads, pro, rs):
    cls_w = {c["name"]: c["track_width"]["value"] for c in rs["classes"]}
    dflt = cls_w.get("Default", min(cls_w.values()) if cls_w else 0.0)
    pats = pro.get("net_settings", {}).get("netclass_patterns", []) or []
    rows = []
    for n, lst in segs_d.items():
        ln = sum(l for _, l in lst)
        if ln < MIN_LEN:
            continue
        c = net_class(n, pats)
        cw = cls_w.get(c, dflt)
        dw = wmedian(lst)
        ow = wmedian(segs_o.get(n, []))
        fl = flag_wide(dw, cw, dflt)
        f = features(n, pads.get(n, {"pads": 0, "area": 0.0, "kinds": set()}))
        rows.append({"net": n, "d_len": round(ln, 2), "d_w": dw, "class": c, "class_w": cw, "o_w": ow, "flag": fl,
                     "below": below_class(ow, cw), "pred_B": predict_B(f), "pads": f["pads"], "area": round(f["area"], 3)})
    return rows


def suites():
    for sub in sorted(DEV.iterdir()):
        yield "dev-v2", sub.name, sub.name.replace("pcbench__", "", 1), sub / "s0" / "routed.kicad_pcb", sub / "s0" / "routed.kicad_pro", Path("eval/suites/rs/dev-v2-rs") / sub.name / "input.rules.json"
    for sub in sorted(PLC.iterdir()):
        yield "place-v2", sub.name, sub.name, sub / "routed.kicad_pcb", sub / "routed.kicad_pro", Path("eval/suites/rs/place-v2-rs") / sub.name / "input.rules.json"


def main():
    allrows = []
    meta = {}
    for suite, bid, fid, routed, pro, rsp in suites():
        raw = FIX / fid / "raw.kicad_pcb"
        if not (raw.exists() and routed.exists() and rsp.exists() and pro.exists()):
            meta[(suite, bid)] = None
            continue
        try:
            rs = json.loads(rsp.read_text())
            segs_d, pads = read_board(raw)
            segs_o, _ = read_board(routed)
            rows = board_rows(segs_d, segs_o, pads, json.loads(pro.read_text()), rs)
        except Exception as e:  # noqa: BLE001
            meta[(suite, bid)] = None
            print("FAIL", bid, str(e)[:60], file=sys.stderr)
            continue
        meta[(suite, bid)] = rs.get("band")
        d = OUT / suite
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{bid}.json").write_text(json.dumps({"board": bid, "band": rs.get("band"), "nets": rows}, indent=1))
        allrows += [dict(r, suite=suite, board=bid, band=rs.get("band")) for r in rows]
    summ = {}
    for suite in ("dev-v2", "place-v2"):
        for band in ("small", "medium", "large"):
            rr = [r for r in allrows if r["suite"] == suite and r["band"] == band]
            bs = {r["board"] for r in rr if r["flag"]}
            summ[f"{suite}/{band}"] = {"boards_measured": len({r["board"] for r in rr}), "boards_flagged": len(bs),
                                       "A": sum(r["flag"] == "A" for r in rr), "B": sum(r["flag"] == "B" for r in rr),
                                       "below_class": sum(r["below"] for r in rr),
                                       "below_boards": sorted({r["board"] for r in rr if r["below"]})[:3]}
    names = collections.Counter(r["net"] for r in allrows if r["flag"])
    boards = sorted({(r["suite"], r["board"]) for r in allrows})
    test = {b for i, b in enumerate(boards) if i % 2}
    tp = fp = fn = 0
    for r in allrows:
        if (r["suite"], r["board"]) in test:
            y, p = r["flag"] == "B", r["pred_B"]
            tp += y and p
            fp += (not y) and p
            fn += y and not p
    # B vs all other nets >= 5 mm, plus A as not-B
    summ["top_flagged_names"] = names.most_common(15)
    summ["predictor"] = {"rule": "power-like name token + connector/fuse/inductor/MOSFET pad + >=3 pads", "test_boards": len(test),
                         "B_in_test": tp + fn, "tp": tp, "fp": fp, "fn": fn,
                         "precision": round(tp / (tp + fp), 3) if tp + fp else None, "recall": round(tp / (tp + fn), 3) if tp + fn else None}
    summ["nets_total"] = len(allrows)
    summ["boards_unmeasured"] = sorted(f"{k[0]}/{k[1]}" for k, v in meta.items() if v is None)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    for k, v in summ.items():
        if "/" in k:
            print(k, v["boards_measured"], "flagged", v["boards_flagged"], "A", v["A"], "B", v["B"], "below", v["below_class"], v["below_boards"])
    print("names", summ["top_flagged_names"])
    print("predictor", summ["predictor"])
    print("unmeasured", len(summ["boards_unmeasured"]))


if __name__ == "__main__":
    main()
