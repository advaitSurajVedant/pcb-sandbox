"""E546: karabas-nano wire opens. Per open: designer's own copper path (else straight line, marked), stations every 1 mm,
does a track centre fit there against OUR copper (FITS/NO-ROOM), group-shift test of the covering stacks (E545 logic),
and at the worst station the track count crossing a perpendicular section, ours v designer. Offline, no copper written.
usage: uv run python scripts/e546_karabas.py -> runs/builder/e546/{table.json,report.md,call.md}
Model: our blockers = items whose clearance mask covers the station centre. Those whose mask mid lies right of the centre form the
right group (pushed right by d_r), the rest the left group. Each group SHIFTABLE/CASCADE/STUCK via e545 side_eval
(pad in stack = STUCK). Caveats: edge ignored, longitudinal extent not re-checked, 4 mm window end counted open."""
import json, math, sys
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
src = (ROOT / "scripts/e545_shift.py").read_text()
ns = {"__file__": str(ROOT / "scripts/e545_shift.py")}
exec(compile(src[:src.index("\ndef main():")], "e545", "exec"), ns)
A, neighbour_path, DS, Z = ns["A"], ns["neighbour_path"], ns["DS"], ns["Z"]
items_along, side_eval = ns["items_along"], ns["side_eval"]
OUT = ROOT / "runs/builder/e546"
DESF = ROOT / "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
ST = 1.0
RANK = {"SHIFTABLE": 0, "CASCADE": 1, "STUCK": 2}
RUNS = {1: "fr-keepout@v71-e14-t1", 2: "fr-keepout@v71-e14-t2", 3: "fr-keepout@v71-e14-t3"}


def station(p, n, ly, h, clr, b, own):
    items = items_along(p, n, [ly], h, clr, b, own)
    cov = [it for it in items if it[2][Z]]
    if not cov:
        return None
    out = []
    right = [it for it in cov if np.nonzero(it[2])[0].mean() >= Z]
    left = [it for it in cov if not any(it is r for r in right)]
    for grp, side in ((right, 1), (left, -1)):
        if not grp: continue
        end = max(np.nonzero(it[2])[0].max() for it in grp) if side > 0 else min(np.nonzero(it[2])[0].min() for it in grp)
        d = abs(end - Z) * 0.1 + 0.1
        lab, nets, slack, why = side_eval(items, Z, Z, d, side)
        out.append((lab, d, nets, why))
    lab = max((o[0] for o in out), key=lambda l: RANK[l])
    return {"label": lab, "deficit": round(max(o[1] for o in out), 2),
            "nets": sorted({int(x) for o in out for x in o[2]} | {int(it[1]) for it in cov}),
            "why": ",".join(o[3] for o in out), "cover_nets": sorted({int(it[1]) for it in cov})}


def section(b, p, n, own, half=3.0):
    """tracks (net, layer) of other nets crossing the segment p +- half*n"""
    a = (p[0] - half * n[0], p[1] - half * n[1]); c = (p[0] + half * n[0], p[1] + half * n[1])
    res = {}
    def ccw(A_, B_, C_): return (C_[1] - A_[1]) * (B_[0] - A_[0]) - (B_[1] - A_[1]) * (C_[0] - A_[0])
    for t in b["tracks"]:
        if t[6] in own: continue
        s, e = (t[0], t[1]), (t[2], t[3])
        if ccw(a, s, e) * ccw(c, s, e) < 0 and ccw(a, c, s) * ccw(a, c, e) < 0:
            res.setdefault(b["layers"][t[5]], set()).add(t[6])
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    bd = A.parse_board(DESF)
    dnid = {n: i for i, n in enumerate(bd["nets"])}
    rows = []
    for run, tag in RUNS.items():
        base = ROOT / f"runs/eval/{tag}/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0"
        f = base / "routed.kicad_pcb"
        if not f.exists(): continue
        res = json.load(open(ROOT / f"runs/autopsy/{tag}/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB.json")) \
            if (ROOT / f"runs/autopsy/{tag}/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB.json").exists() else A.autopsy(f, base / "input.kicad_pcb", DESF, kicad=True)
        clr = res["rules"]["clearance"]
        b = A.parse_board(f)
        nid = {n: i for i, n in enumerate(b["nets"])}
        inv = {i: n for n, i in nid.items()}
        for o in res["list"]:
            row = {"run": run, "net": o["net"], "class": o["class"]}
            if o["class"] != "wires":
                row["label"] = "VIA-ROW"; rows.append(row); continue
            me = nid[o["net"]]; w = o["width"]
            pad_at = lambda bb, nn, pt: min((p for p in bb["pads"] if p[7] == nn), key=lambda p: math.hypot(p[0] - pt[0], p[1] - pt[1]))
            sa, sb = pad_at(b, me, o["a"]), pad_at(b, me, o["b"])
            path = None
            if o["net"] in dnid:
                dn = dnid[o["net"]]
                da, db = pad_at(bd, dn, o["a"]), pad_at(bd, dn, o["b"])
                if da is not db: path = neighbour_path(bd, dn, da, db)
            row["path"] = "designer" if path else "straight"
            if not path:
                path = [((sa[0], sa[1]), 0, "p"), ((sb[0], sb[1]), 0, "p")]
            own = {me}
            sts = []
            pts = list(path)
            for (p, ly, _k), (q, ly2, _k2) in zip(pts, pts[1:]):
                if ly != ly2: continue
                L = math.hypot(q[0] - p[0], q[1] - p[1])
                if L < 1e-6: continue
                nrm = (-(q[1] - p[1]) / L, (q[0] - p[0]) / L)
                m = max(int(L // ST), 1)
                for s in range(m + 1):
                    fr = s / m
                    c = (p[0] + (q[0] - p[0]) * fr, p[1] + (q[1] - p[1]) * fr)
                    if min(math.hypot(c[0] - sa[0], c[1] - sa[1]), math.hypot(c[0] - sb[0], c[1] - sb[1])) < 0.8: continue
                    e = station(c, nrm, ly, w / 2, clr, b, own)
                    if e: e.update(at=[round(c[0], 2), round(c[1], 2)], layer=b["layers"][ly], n=[round(nrm[0], 3), round(nrm[1], 3)]); sts.append(e)
            row["n_path_pts"] = len(pts)
            row["path_len"] = round(sum(math.hypot(q[0][0] - p[0][0], q[0][1] - p[0][1]) for p, q in zip(pts, pts[1:])), 1)
            row["n_st"] = len(sts)
            if not sts:
                row["label"] = "FITS"; rows.append(row); print(run, o["net"], "FITS", row["path"]); continue
            worst = max(sts, key=lambda e: (RANK[e["label"]], e["deficit"]))
            row["label"] = worst["label"]
            row["counts"] = {l: sum(1 for e in sts if e["label"] == l) for l in RANK}
            row["max_deficit"] = max(e["deficit"] for e in sts)
            # cross-section at worst station
            ns_ = tuple(worst["n"]); at = tuple(worst["at"])
            ours = section(b, at, ns_, own)
            des = section(bd, at, ns_, {dnid[o["net"]]} if o["net"] in dnid else set())
            dn_names = {l: sorted(bd["nets"][x] for x in v) for l, v in des.items()}
            on_names = {l: sorted(inv[x] for x in v) for l, v in ours.items()}
            oc = sum(len(v) for v in ours.values()); dc = sum(len(v) for v in des.values())
            oset = {x for v in on_names.values() for x in v}; dset = {x for v in dn_names.values() for x in v}
            row["worst"] = {"at": worst["at"], "layer": worst["layer"], "label": worst["label"], "deficit": worst["deficit"], "why": worst["why"],
                            "cover": [inv[x] for x in worst["cover_nets"]], "ours": on_names, "designer": dn_names, "ours_n": oc, "designer_n": dc,
                            "ours_only": sorted(oset - dset)}
            row["detour"] = bool(oc >= dc + 2)
            row["des_full"] = bool(dc >= oc - 1 and dc >= 1)
            rows.append(row)
            print(run, o["net"], row["label"], row["path"], row["max_deficit"], oc, dc, flush=True)
    json.dump(rows, open(OUT / "table.json", "w"), indent=1)
    t1 = [r for r in rows if r["run"] == 1 and r["class"] == "wires"]
    fits = sum(1 for r in t1 if r["label"] in ("FITS", "SHIFTABLE"))
    stuck = [r for r in t1 if r["label"] in ("STUCK", "CASCADE")]
    detour = sum(1 for r in stuck if r.get("detour"))
    full = sum(1 for r in stuck if r.get("des_full") and not r.get("detour"))
    L = ["# E546 report (builder, informational)", "", f"t1 wires {len(t1)}: FITS/SHIFTABLE {fits}, STUCK/CASCADE {len(stuck)} (DETOUR {detour}, FULL-IN-BOTH {full})", "",
         "| run | net | path | label | stations | max deficit | worst at | cover nets | ours v designer tracks | ours-only nets |", "|--|--|--|--|--|--|--|--|--|--|"]
    for r in rows:
        w = r.get("worst") or {}
        L.append(f"| t{r['run']} | {r['net']} | {r.get('path','')} | {r['label']} | {r.get('n_st','')} | {r.get('max_deficit','')} | {w.get('at')} {w.get('layer','')} | {w.get('cover')} | {w.get('ours_n')} v {w.get('designer_n')} | {w.get('ours_only')} |")
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    call = "SHIFT" if fits >= 5 else "DETOUR" if detour >= 5 else "FULL-IN-BOTH" if full >= 5 else "MIXED"
    (OUT / "call.md").write_text(f"{call}\n# E546 call (informational)\nt1 wires {len(t1)}: FITS/SHIFTABLE {fits}, DETOUR {detour}, FULL-IN-BOTH {full}.\nCaveats: edge ignored; shifted wires' longitudinal extent not re-checked; window end counted open.\n")
    print(call, fits, detour, full)


main()
