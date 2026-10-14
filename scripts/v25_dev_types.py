"""pcb-wtku [measure, informational]: copper error types on the 28 stored routes of v25-dev-check. No routing.
  v25_dev_types.py score [max_s]   score missing route sides (cached per side in runs/builder/v25-dev-types/cache/)
  v25_dev_types.py control         method control on a copy of one widened board (one piece set to 2 mm)
  v25_dev_types.py report          table.tsv, items.tsv, summary.json
"""
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())
from eval import metrics, drc, sexpr, geom  # noqa: E402
from router.fr_keepout import keepout  # noqa: E402

SRC = Path("runs/builder/v25-dev-check")
OUT = Path("runs/builder/v25-dev-types")
CACHE = OUT / "cache"
COPPER = ["clearance", "shorting_items", "tracks_crossing", "hole_clearance", "copper_edge_clearance"]
BOARDS = sorted(p.name for p in SRC.iterdir() if p.is_dir())
WIDENED = ["wavegen_waveform-generator", "kitspace_flypi", "beast-phat_beast-phat", "mechkeys_isp"]


def piece_kind(tree):
    out = {}
    for c in tree[1:]:
        if isinstance(c, list) and sexpr.head(c) in ("segment", "arc", "via"):
            u = geom.uuid_of(c)
            if u:
                out[u] = sexpr.head(c)
    return out


def score_one(placed, routed):
    t = metrics.tiers(str(placed), str(routed))
    tree = sexpr.parse_file(routed)
    metrics._normalize_uuids(tree)
    nets = metrics.item_nets(tree)
    kinds = piece_kind(tree)
    with tempfile.TemporaryDirectory(prefix="v25t-") as td:
        work = metrics._write(tree, Path(td) / "routed.kicad_pcb")
        r = drc.run(work, rules_from=placed, severity_overrides=metrics.POLICY, return_report=True)
    items = []
    for v in r["report"].get("violations") or []:
        if v.get("type") in metrics.ENV_TYPES or v.get("type") == "unconnected_items":
            continue
        its = v.get("items") or []
        items.append({"type": v.get("type"), "severity": v.get("severity"), "desc": v.get("description"),
                      "items": [{"uuid": i.get("uuid"), "net": nets.get(i.get("uuid") or ""),
                                 "kind": kinds.get(i.get("uuid") or ""), "d": i.get("description")} for i in its]})
    return {"T0": t["T0_integrity_ok"], "T1": t["T1_shorts"], "T2": t["T2_legal_completion"],
            "T3": t["T3_drc_errors"], "types": t["detail"].get("error_types", {}), "flags": t["flags"],
            "err": t["detail"].get("error"), "items": items}


def score(max_s=500):
    CACHE.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    for b in BOARDS:
        for side in ("on2", "off"):
            f = CACHE / f"{b}__{side}.json"
            d = SRC / b / side
            if f.exists() or not (d / "routed.kicad_pcb").exists():
                continue
            if time.monotonic() - t0 > max_s:
                continue
            try:
                res = score_one(d / "placed.kicad_pcb", d / "routed.kicad_pcb")
            except Exception as e:  # noqa: BLE001
                res = {"fail": f"{type(e).__name__}: {e}"[:300]}
            f.write_text(json.dumps(res))
    print(json.dumps({"cached": len(list(CACHE.glob("*.json"))), "of": 2 * len(BOARDS)}))


def narrow_nets(b):
    """nets with a wire narrower than the DSN class width in side off's Freerouting session files (the widened
    side's own session file is overwritten after widening, so side off's pass-1/pass-2 sessions are the source)."""
    d = SRC / b / "off" / "fr-work"
    cw = keepout.dsn_class_widths((d / "board.dsn").read_text())
    out = set()
    for f in d.glob("*.ses"):
        t = f.read_text()
        u = int(re.search(r"resolution\s+um\s+(\d+)", t).group(1)) * 1000
        for p in re.split(r"(?=\(net\s)", t):
            h = re.match(r"\(net\s+(\"[^\"]*\"|[^\s()]+)", p)
            if not h or h.group(1).strip('"') not in cw:
                continue
            lo = cw[h.group(1).strip('"')] * u
            if any(float(q.group(1)) < lo - 1e-6 for q in
                   re.finditer(r"\(path\s+(?:\"[^\"]*\"|\S+)\s+([\d.]+)", p)):
                out.add(h.group(1).strip('"'))
    return out


def control():
    b = "pcbench__wavegen_waveform-generator"
    nn = sorted(narrow_nets(b))
    d = SRC / b / "on2"
    tree = sexpr.parse_file(d / "routed.kicad_pcb")
    nm = geom.netmap(tree)
    hit = None
    for c in tree[1:]:
        if isinstance(c, list) and sexpr.head(c) == "segment" and geom.net_of(c, nm) in nn:
            hit = c
            break
    sexpr.find(hit, "width")[1] = "2"
    cdir = OUT / "control"
    cdir.mkdir(parents=True, exist_ok=True)
    out = cdir / "routed.kicad_pcb"
    out.write_text(sexpr.dump(tree))
    for ext in (".kicad_pro", ".kicad_dru"):
        if (d / ("routed" + ext)).exists():
            (cdir / ("routed" + ext)).write_bytes((d / ("routed" + ext)).read_bytes())
    res = score_one(d / "placed.kicad_pcb", out)
    base = json.loads((CACHE / f"{b}__on2.json").read_text())

    def K(r):
        return sum(r["types"].get(t, 0) for t in COPPER)

    def named(r):
        return [i for i in r["items"] if i["type"] in COPPER and any(x["net"] in nn for x in i["items"])]

    r = {"net_modified": geom.net_of(hit, nm), "K_before": K(base), "K_after": K(res), "WN_before": len(named(base)),
         "WN_after": len(named(res)), "sees": K(res) > K(base) and len(named(res)) > len(named(base))}
    (OUT / "control.json").write_text(json.dumps(r, indent=1))
    print(json.dumps(r))


def report():
    rows, items, per, fails = [], [], {}, []
    for b in BOARDS:
        for side in ("on2", "off"):
            f = CACHE / f"{b}__{side}.json"
            if not f.exists():
                fails.append(f"{b}/{side}:missing")
                continue
            r = json.loads(f.read_text())
            if "fail" in r or r.get("err"):
                fails.append(f"{b}/{side}:{r.get('fail') or r.get('err')}")
                continue
            ty = r["types"]
            K = sum(ty.get(t, 0) for t in COPPER)
            other = sum(v for k, v in ty.items() if k not in COPPER)
            lg = (SRC / b / side / "router.log").read_text()
            m = re.search(r'"ses_widened": (\d+), "ses_class_widened": (\d+)', lg)
            rows.append({"board": b, "side": side, "T0": r["T0"], "T1": r["T1"], "T2": r["T2"], "T3": r["T3"],
                         **{t: ty.get(t, 0) for t in COPPER}, "K": K, "other": other,
                         "ses_widened": (f"{m.group(1)}+{m.group(2)}" if m and side == "on2" else "")})
            per[(b, side)] = (r, K)
    d = {}
    for b in BOARDS:
        if (b, "on2") in per and (b, "off") in per:
            d[b] = per[(b, "on2")][1] - per[(b, "off")][1]
    ctrl = [v for k, v in d.items() if k[len("pcbench__"):] not in WIDENED]
    cmax = max([0] + ctrl)
    WN = {}
    for w in WIDENED:
        b = "pcbench__" + w
        nn = narrow_nets(b)
        if (b, "on2") not in per:
            continue
        n = 0
        for it in per[(b, "on2")][0]["items"]:
            if it["type"] not in COPPER:
                continue
            for x in it["items"]:
                if x["net"] in nn and x["kind"] in ("segment", "arc"):
                    n += 1
                    items.append([w, it["type"], " | ".join(str(y["d"]) for y in it["items"]), x["net"], it["desc"]])
                    break
        WN[w] = {"WN": n, "nets": sorted(nn)}
    tsum = {s: {k: round(sum((per[(b, s)][0][k] or 0) for b in BOARDS if (b, s) in per), 4) for k in ("T2", "T3")}
            for s in ("on2", "off")}
    if len(fails) > 2:
        word = "NOT MEASURED"
    elif any(v["WN"] > 0 for v in WN.values()):
        word = "COSTS"
    elif any(d.get("pcbench__" + w, 0) > cmax for w in WIDENED):
        word = "SPREAD"
    else:
        word = "NO-COST"
    ctl = json.loads((OUT / "control.json").read_text()) if (OUT / "control.json").exists() else None
    cols = ["board", "side", "T0", "T1", "T2", "T3"] + COPPER + ["K", "other", "ses_widened"]
    with open(OUT / "table.tsv", "w") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows:
            f.write("\t".join(str(r[c]) for c in cols) + "\n")
    with open(OUT / "items.tsv", "w") as f:
        f.write("board\ttype\titems\tnet\tdescription\n")
        for i in items:
            f.write("\t".join(str(x).replace("\t", " ").replace("\n", " ") for x in i) + "\n")
    s = {"word": word, "label": "informational", "d": {k[len("pcbench__"):]: v for k, v in d.items()},
         "control_boards_max_d": cmax, "WN": WN,
         "narrow_net_source": "side off's Freerouting session files (board.ses, p2-*.ses) under fr-work: nets with "
                              "a wire narrower than the DSN class width (side on2's own sessions are overwritten "
                              "after widening)",
         "method_control": ctl, "sums": tsum,
         "sums_note": "today's scorer knows no width rule: the pin's side (off) is not charged for thin pieces",
         "failed": fails}
    (OUT / "summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps({"word": word, "cmax": cmax, "WN": {k: v["WN"] for k, v in WN.items()}, "fails": len(fails),
                      "d_widened": {w: d.get("pcbench__" + w) for w in WIDENED},
                      "ctl": ctl and ctl["sees"], "sums": tsum}))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = sys.argv[1]
    if cmd == "score":
        score(float(sys.argv[2]) if len(sys.argv) > 2 else 500)
    elif cmd == "control":
        control()
    else:
        report()
