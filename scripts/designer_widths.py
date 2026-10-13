"""pcb-5fjr: the designer's own track widths against the widths our stored results use. Informational, routes nothing.

Run: uv run python scripts/designer_widths.py [--out DIR]
Output (default runs/builder/designer-widths/): boards.tsv, nets.tsv, summary.json; prints one JSON summary.
"""
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "scripts")

TOL = 0.001
OUT = Path("runs/builder/designer-widths")
FIX = Path("runs/fixtures")
P2 = Path("runs/eval/joint-search-v2-place-v2-e7-r1/place-v2")
D2 = Path("runs/eval/fr-keepout@v21-e7-c1/dev-v2")
CACHE = Path("runs/builder/open-conn-human/cache")
CONN = Path("runs/builder/open-conn-human/conn.tsv")


def _s(x):
    return str(x) if not isinstance(x, list) else ""


def nn(name):
    return (name or "").replace("{", "").replace("}", "")


def width_hist(tree):
    """net name -> Counter(width), from segments and arcs of a parsed board."""
    from eval import sexpr as sx

    nets = {}
    for n in sx.children(tree, "net"):
        if len(n) >= 3:
            nets[_s(n[1])] = nn(_s(n[2]))
    out = collections.defaultdict(collections.Counter)
    for kind in ("segment", "arc"):
        for sg in sx.children(tree, kind):
            w, n = sx.find(sg, "width"), sx.find(sg, "net")
            if w is None or n is None:
                continue
            try:
                wv = round(float(w[1]), 4)
            except (TypeError, ValueError):
                continue
            out[nets.get(_s(n[1]), nn(_s(n[1])))][wv] += 1
    return out


def file_classes(tree):
    """(class table name -> width from net_class nodes, trace_min or None, format version or None)."""
    from eval import sexpr as sx

    cls = {}
    for nc in sx.children(tree, "net_class"):
        tw = sx.find(nc, "trace_width")
        if tw is not None and len(tw) > 1:
            cls[_s(nc[1])] = float(tw[1])
    setup = sx.find(tree, "setup")
    tm = sx.find(setup, "trace_min") if setup is not None else None
    ver = sx.find(tree, "version")
    return cls, (float(tm[1]) if tm is not None and len(tm) > 1 else None), (_s(ver[1]) if ver is not None else None)


def pro_classes(pro_path):
    """(name -> track_width from .kicad_pro net_settings, min_track_width or None)."""
    try:
        p = json.loads(Path(pro_path).read_text())
    except Exception:  # noqa: BLE001
        return {}, None
    cls = {c.get("name"): c.get("track_width") for c in p.get("net_settings", {}).get("classes", []) if c.get("track_width") is not None}
    mt = p.get("board", {}).get("design_settings", {}).get("rules", {}).get("min_track_width")
    return cls, mt


def open_by_net(pairs):
    c = collections.Counter()
    for a, b in pairs:
        c[nn(a[3] or b[3])] += 1
    return c


def compare(des, ours, given, open_nets, tol=TOL):
    """Counts for one board. des, ours: net -> Counter(width); given: net -> router class width; open_nets: net -> open connections."""
    joined = [n for n in des if n in ours]
    unjoined = len([n for n in des if n not in ours]) + len([n for n in ours if n not in des])
    dmin_board = min((min(c) for c in des.values() if c), default=None)
    rows, c1, c3, open3, n2, d2 = [], 0, 0, 0, 0, 0
    for n in sorted(set(des) | set(ours)):
        d, o = des.get(n), ours.get(n)
        dm, om = (min(d) if d else None), (min(o) if o else None)
        multi = lambda c: bool(c) and max(c) - min(c) > tol  # noqa: E731
        r = {"net": n, "joined": bool(d and o), "d_min": dm, "d_max": max(d) if d else None, "o_min": om,
             "o_max": max(o) if o else None, "given": given.get(n), "d_multi": multi(d), "o_multi": multi(o)}
        r["c1"] = bool(d and o and om < dm - tol)
        r["c3"] = bool(d and o and given.get(n) is not None and dm < given[n] - tol)
        r["open3"] = open_nets.get(n, 0) if r["c3"] else 0
        c1 += r["c1"]
        c3 += r["c3"]
        open3 += r["open3"]
        n2 += r["o_multi"]
        d2 += r["d_multi"]
        rows.append(r)
    c1_board = 0
    if dmin_board is not None:
        c1_board = sum(k for c in ours.values() for w, k in c.items() if w < dmin_board - tol)
    return {"joined": len(joined), "unjoined": unjoined, "c1_net": c1, "c1_board": c1_board, "n2": n2,
            "d_n2": d2, "c3": c3, "open3": open3, "rows": rows}


def dsn_given(dsn):
    from open_conn_human import dsn_widths

    return dsn_widths(dsn) if Path(dsn).exists() else {}


def hist_str(tree_hist):
    t = collections.Counter()
    for c in tree_hist.values():
        t.update(c)
    return t


def one_board(suite, bid, fix_id, rdir, routed, dsn, pro, req, open_nets, nopen):
    from eval import sexpr as sx

    row = {"suite": suite, "board": bid, "status": "OK"}
    raw = FIX / fix_id / "raw.kicad_pcb"
    if not raw.exists():
        row["status"] = "NO-REFERENCE"
        return row, []
    try:
        dt = sx.parse_file(raw)
        des = width_hist(dt)
        dcls, dtm, ver = file_classes(dt)
    except Exception as e:  # noqa: BLE001
        row.update(status="PARSE-FAIL", err=str(e)[:80])
        return row, []
    try:
        ours = width_hist(sx.parse_file(routed))
    except Exception as e:  # noqa: BLE001
        row.update(status="PARSE-FAIL", err="ours " + str(e)[:80])
        return row, []
    ocls, omin = pro_classes(pro)
    given = dsn_given(dsn)
    r = compare(des, ours, given, open_nets)
    dh, oh = hist_str(des), hist_str(ours)
    row.update(version=ver, d_classes=json.dumps(dcls, sort_keys=True) if dcls else "NOT-IN-FILE",
               o_classes=json.dumps(ocls, sort_keys=True), d_trace_min=dtm, o_min_stated=omin,
               classes_equal=("n/a" if not dcls else ("equal" if {k: round(v, 4) for k, v in dcls.items()} == {k: round(v, 4) for k, v in ocls.items()} else "differ")),
               d_segs=json.dumps(dict(sorted(dh.items()))), d_min=min(dh) if dh else None, d_max=max(dh) if dh else None,
               d_nets_multi=r["d_n2"], o_segs=json.dumps(dict(sorted(oh.items()))), o_min=min(oh) if oh else None,
               n2=r["n2"], c1_net=r["c1_net"], c1_board=r["c1_board"], c3=r["c3"], open3=r["open3"],
               connections=req, open_total=nopen, joined=r["joined"], unjoined=r["unjoined"])
    return row, [dict(suite=suite, board=bid, **x) for x in r["rows"] if x["joined"] or x["d_min"] is not None or x["o_min"] is not None]


def place_v2():
    rows = {json.loads(ln)["board"]: json.loads(ln) for ln in (P2 / "rows.jsonl").read_text().splitlines()}
    out = []
    for b, r in sorted(rows.items()):
        d = P2 / b
        t = r.get("tiers", {})
        open_nets, nopen = collections.Counter(), None
        rep = d / "routed_drc.json"
        if rep.exists():
            from open_conn_human import open_pairs

            pairs = open_pairs(json.loads(rep.read_text()))
            open_nets, nopen = open_by_net(pairs), len(pairs)
        out.append(("place-v2", b, b, d, Path(t.get("routed") or d / "routed.kicad_pcb"), d / "fr-work" / "board.dsn",
                    d / "routed.kicad_pro", t.get("detail", {}).get("required"), open_nets, nopen))
    return out


def dev_v2():
    out = []
    for ln in (D2 / "results.jsonl").read_text().splitlines():
        r = json.loads(ln)
        b = r["board"]
        d = D2 / b / "s0"
        cf = CACHE / f"A__{b}__c1.json"
        open_nets, nopen = collections.Counter(), 0
        if cf.exists():
            pairs = json.loads(cf.read_text())["pairs"]
            open_nets, nopen = open_by_net(pairs), len(pairs)
        out.append(("dev-v2", b, b.replace("pcbench__", "", 1), d, d / "routed.kicad_pcb", d / "fr-work" / "board.dsn",
                    d / "input.kicad_pro", r["tiers"]["detail"].get("required"), open_nets, nopen))
    return out


def riser_tally():
    from eval import sexpr as sx

    board = "newer-motor-controllers_stm32f407riser"
    hist = width_hist(sx.parse_file(FIX / board / "raw.kicad_pcb"))
    nets = sorted({nn(ln.split("\t")[3]) for ln in CONN.read_text().splitlines()[1:]
                   if ln.split("\t")[1] == board and ln.split("\t")[6] == "NARROWER"})
    tally = collections.Counter()
    for n in nets:
        c = hist.get(n)
        tally[(min(c), max(c)) if c else "NOT-IN-DESIGNER-FILE"] += 1
    return {"nets": len(nets), "tally": {str(k): v for k, v in sorted(tally.items(), key=str)}}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = place_v2() + dev_v2()
    brows, nrows = [], []
    for j in jobs:
        b, n = one_board(j[0], j[1], j[2], j[3], j[4], j[5], j[6], j[7], j[8], j[9])
        b["_req"], b["_open3"] = j[7], b.get("open3", 0)
        brows.append(b)
        nrows += n
    summ = {}
    for suite in ("place-v2", "dev-v2"):
        bs = [b for b in brows if b["suite"] == suite]
        ok = [b for b in bs if b["status"] == "OK"]
        bad = [b["board"] for b in bs if b["status"] != "OK"]
        sc = {"boards": len(bs), "parsed": len(ok), "not_ok": bad}
        sc["unjoined_gt_joined"] = [b["board"] for b in ok if b["unjoined"] > b["joined"]]
        sc["NOT_MEASURED"] = (len(bad) + len(sc["unjoined_gt_joined"])) > 0.2 * max(len(bs), 1)
        f1 = [b for b in ok if b["c1_net"] or b["c1_board"]]
        sc["W1"] = "R1-CLEAN" if not f1 else "R1-FLAGS"
        sc["W1_boards"] = {b["board"]: [b["c1_net"], b["c1_board"]] for b in f1}
        f2 = [b for b in ok if b["n2"]]
        sc["W2"] = "R2-CLEAN" if not f2 else "R2-NECKS"
        sc["W2_boards"] = {b["board"]: b["n2"] for b in f2}
        sc["W2_designer_nets_multi_total"] = sum(b["d_nets_multi"] for b in ok)
        reach = sum((b["open3"] / b["connections"]) for b in ok if b.get("connections")) / max(len(bs), 1)
        sc["W3_reach"] = round(reach, 5)
        sc["W3"] = "WIDTH-REACH" if reach >= 0.01 else "SMALL"
        sc["W3_boards"] = {b["board"]: [b["open3"], b["connections"]] for b in ok if b["open3"]}
        sc["W4"] = "CLASSES-EQUAL" if all(b["classes_equal"] != "differ" for b in ok) else "CLASSES-DIFFER"
        sc["W4_differ"] = [b["board"] for b in ok if b["classes_equal"] == "differ"]
        sc["W4_not_in_file"] = sum(1 for b in ok if b["classes_equal"] == "n/a")
        summ[suite] = sc
    summ["riser"] = riser_tally()
    cols = ["suite", "board", "status", "version", "d_classes", "o_classes", "classes_equal", "d_trace_min", "o_min_stated",
            "d_segs", "d_min", "d_max", "d_nets_multi", "o_segs", "o_min", "n2", "c1_net", "c1_board", "c3", "open3",
            "connections", "open_total", "joined", "unjoined"]
    with open(OUT / "boards.tsv", "w") as f:
        f.write("\t".join(cols) + "\n")
        for b in brows:
            f.write("\t".join(str(b.get(c, "")) for c in cols) + "\n")
    nc = ["suite", "board", "net", "joined", "d_min", "d_max", "o_min", "o_max", "given", "d_multi", "o_multi", "c1", "c3", "open3"]
    with open(OUT / "nets.tsv", "w") as f:
        f.write("\t".join(nc) + "\n")
        for r in nrows:
            f.write("\t".join(str(r.get(c, "")) for c in nc) + "\n")
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({s: {k: v for k, v in summ[s].items() if k in ("boards", "parsed", "NOT_MEASURED", "W1", "W2", "W3", "W3_reach", "W4")}
                      for s in ("place-v2", "dev-v2")} | {"riser": summ["riser"]}))


if __name__ == "__main__":
    main()
