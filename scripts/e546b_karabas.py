"""E546 step 2: why the designer fits more tracks through the same 4 mm: PITCH / LAYER / OURS-ONLY. Offline.
usage: uv run python scripts/e546b_karabas.py -> runs/builder/e546/{call2.md,table2.json,report2.md}
Reuses scripts/e546_karabas.py (station logic). Per row (6 designer-path rows) at its worst + 3 next-worst stations.
Free width = 4 mm window - sum(width+clearance) of other-net tracks on the layer (pads/vias not counted)."""
import json, math, statistics as S, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "scripts/e546_karabas.py").read_text()
ns = {"__file__": str(ROOT / "scripts/e546_karabas.py")}
exec(compile(src[:src.index("\ndef main():")], "e546", "exec"), ns)
A, neighbour_path, station, RANK, RUNS, DESF, OUT = (ns[k] for k in "A neighbour_path station RANK RUNS DESF OUT".split())
items_along = ns["items_along"]
import numpy as np
_e545 = {"__file__": str(ROOT / "scripts/e545_shift.py")}
exec(compile((ROOT / "scripts/e545_shift.py").read_text().split("\ndef main():")[0], "e545", "exec"), _e545)
DS, Z = _e545["DS"], _e545["Z"]


def mitems(b, at, n, own, layer, h, clr, wset=None):
    """blocked-centre masks over DS for one layer: [(kind, netname, mask)] (same model as step 1; wset replaces track widths)"""
    li = b["layers"].index(layer)
    its = items_along(at, n, [li], h, clr, b, own)
    out = []
    for it in its:
        m = it[2]
        if wset and it[0] == "t":
            t = b["tracks"][it[3]]; x1, y1, x2, y2, w = t[:5]
            pts = np.array(at) + DS[:, None] * np.array(n); dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy or 1
            u = np.clip(((pts[:, 0] - x1) * dx + (pts[:, 1] - y1) * dy) / L, 0, 1)
            m = (np.hypot(pts[:, 0] - x1 - u * dx, pts[:, 1] - y1 - u * dy) - wset / 2 - h) < clr
        nm = b["nets"][it[1]] if it[1] < len(b["nets"]) else str(it[1])
        out.append((it[0], nm, m))
    return out


def fit_of(its):
    blk = np.zeros(len(DS), bool)
    for _, _, m in its: blk |= m
    if blk[Z]: 
        fr = np.nonzero(~blk)[0]
        return {"fit": False, "run": 0.0, "off": round(float(np.abs(fr - Z).min() * 0.1), 1) if len(fr) else None}
    a = Z
    while a > 0 and not blk[a - 1]: a -= 1
    c = Z
    while c < len(DS) - 1 and not blk[c + 1]: c += 1
    return {"fit": True, "run": round((c - a) * 0.1, 1), "off": 0.0}


ST = 1.0; WIN = 4.0
ROWS = ["/D7", "/A1", "/A8", "/ROM_A15", "/SPECIAL", "/AY_OUT_R"]
EXCL = ["BUSACK", "RFSH", "BUS_IORQGE", "/A15"]


def cross(b, p, n, own, half=WIN / 2):
    """tracks of other nets crossing p +- half*n: {layer: [(s, w, net)]}, s = signed position along n"""
    out = {}
    for t in b["tracks"]:
        if t[6] in own: continue
        x1, y1, x2, y2, w = t[:5]
        if min(x1, x2) - 3 > p[0] or max(x1, x2) + 3 < p[0] or min(y1, y2) - 3 > p[1] or max(y1, y2) + 3 < p[1]: continue
        dx, dy = x2 - x1, y2 - y1
        det = n[0] * (-dy) - n[1] * (-dx)
        if abs(det) < 1e-9: continue
        rx, ry = x1 - p[0], y1 - p[1]
        s = (rx * (-dy) - ry * (-dx)) / det
        u = (n[0] * ry - n[1] * rx) / det
        if 0 <= u <= 1 and -half <= s <= half:
            out.setdefault(b["layers"][t[5]], []).append((s, w, t[6]))
    return out


def obst(b, at, n, own, layer, clr, wset=None):
    """obstacle intervals (lo, hi, kind, netname, centre) on the line at+-s*n, one layer, expanded by clearance.
    Tracks use width/|sin(angle to the line)|; pads/vias use a circle of the larger half-size (conservative)."""
    li = b["layers"].index(layer); res = []
    tdir = (-n[1], n[0])
    for t in b["tracks"]:
        if t[6] in own or t[5] != li: continue
        x1, y1, x2, y2, w = t[:5]
        if min(x1, x2) - 3 > at[0] or max(x1, x2) + 3 < at[0] or min(y1, y2) - 3 > at[1] or max(y1, y2) + 3 < at[1]: continue
        dx, dy = x2 - x1, y2 - y1; Ln = math.hypot(dx, dy) or 1
        det = n[0] * (-dy) - n[1] * (-dx)
        if abs(det) < 1e-9: continue
        rx, ry = x1 - at[0], y1 - at[1]
        sg = (rx * (-dy) - ry * (-dx)) / det; u = (n[0] * ry - n[1] * rx) / det
        if not (0 <= u <= 1): continue
        sn = abs(dx * n[1] - dy * n[0]) / Ln
        ww = (wset if wset else w) / max(sn, 0.2)
        res.append((sg - ww / 2 - clr, sg + ww / 2 + clr, "t", b["nets"][t[6]], sg))
    for v in b["vias"]:
        if v[4] in own: continue
        rx, ry = v[0] - at[0], v[1] - at[1]; sg = rx * n[0] + ry * n[1]; tt = rx * tdir[0] + ry * tdir[1]
        R = v[2] / 2 + clr
        if abs(tt) < R:
            h = math.sqrt(R * R - tt * tt); res.append((sg - h, sg + h, "v", b["nets"][v[4]], sg))
    for pd in b["pads"]:
        if pd[7] in own or not (int(pd[6]) >> li) & 1: continue
        rx, ry = pd[0] - at[0], pd[1] - at[1]; sg = rx * n[0] + ry * n[1]; tt = rx * tdir[0] + ry * tdir[1]
        R = max(pd[2], pd[3]) / 2 + clr
        if abs(tt) < R:
            h = math.sqrt(R * R - tt * tt); res.append((sg - h, sg + h, "p", b["nets"][pd[7]], sg))
    return res


def gaps(ob, hw=WIN / 2):
    """(largest free gap, total free, free gap containing the path centre s=0) of the window; 0 if the centre is covered"""
    iv = sorted((max(o[0], -hw), min(o[1], hw)) for o in ob if o[1] > -hw and o[0] < hw)
    g = []; cur = -hw; c0 = 0.0
    for lo, hi in iv:
        if lo > cur:
            g.append(lo - cur)
            if cur < 0 < lo: c0 = lo - cur
        cur = max(cur, hi)
    if cur < hw:
        g.append(hw - cur)
        if cur < 0 < hw: c0 = hw - cur
    return round(max(g, default=0), 2), round(sum(g), 2), round(c0, 2)


def stats(tr):
    if not tr: return {"n": 0, "w_med": None, "w_min": None, "c2c_med": None, "c2c_min": None}
    ss = sorted(x[0] for x in tr); c = [b - a for a, b in zip(ss, ss[1:])]
    ws = [x[1] for x in tr]
    return {"n": len(tr), "w_med": round(S.median(ws), 3), "w_min": round(min(ws), 3),
            "c2c_med": round(S.median(c), 3) if c else None, "c2c_min": round(min(c), 3) if c else None}


def free(tr, clr):
    return round(WIN - sum(x[1] + clr for x in tr), 2)


def main():
    bd = A.parse_board(DESF); dnid = {n: i for i, n in enumerate(bd["nets"])}
    gw_d = round(S.median(t[4] for t in bd["tracks"]), 3)
    out = []; glob = {}
    for run in (1, 2):
        tag = RUNS[run]
        base = ROOT / f"runs/eval/{tag}/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0"
        f = base / "routed.kicad_pcb"
        res = json.load(open(ROOT / f"runs/autopsy/{tag}/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB.json"))
        clr = res["rules"]["clearance"]
        b = A.parse_board(f); nid = {n: i for i, n in enumerate(b["nets"])}
        glob[run] = {"clr": clr, "w_med_ours": round(S.median(t[4] for t in b["tracks"]), 3), "w_med_designer": gw_d}
        for o in res["list"]:
            if o["class"] != "wires" or o["net"] not in ROWS: continue
            me = nid[o["net"]]; w = o["width"]; dn = dnid[o["net"]]
            pad_at = lambda bb, nn, pt: min((p for p in bb["pads"] if p[7] == nn), key=lambda p: math.hypot(p[0] - pt[0], p[1] - pt[1]))
            sa, sb = pad_at(b, me, o["a"]), pad_at(b, me, o["b"]); da, db = pad_at(bd, dn, o["a"]), pad_at(bd, dn, o["b"])
            path = neighbour_path(bd, dn, da, db)
            sts = []
            for (p, ly, _), (q, ly2, _) in zip(path, path[1:]):
                if ly != ly2: continue
                L = math.hypot(q[0] - p[0], q[1] - p[1])
                if L < 1e-6: continue
                nrm = (-(q[1] - p[1]) / L, (q[0] - p[0]) / L); m = max(int(L // ST), 1)
                for s in range(m + 1):
                    c = (p[0] + (q[0] - p[0]) * s / m, p[1] + (q[1] - p[1]) * s / m)
                    if min(math.hypot(c[0] - sa[0], c[1] - sa[1]), math.hypot(c[0] - sb[0], c[1] - sb[1])) < 0.8: continue
                    e = station(c, nrm, ly, w / 2, clr, b, {me})
                    if e: e.update(at=c, n=nrm, ly=ly); sts.append(e)
            sts.sort(key=lambda e: (-RANK[e["label"]], -e["deficit"]))
            picked = []
            for e in sts:
                if all(math.hypot(e["at"][0] - q["at"][0], e["at"][1] - q["at"][1]) >= 1.5 for q in picked): picked.append(e)
                if len(picked) == 4: break
            rec = {"run": run, "net": o["net"], "w": w, "stations": []}
            for e in picked:
                at, nrm = e["at"], e["n"]
                dtr = [t for t in bd["tracks"] if t[6] == dn]

                def dist(t, at=at):
                    dx, dy = t[2] - t[0], t[3] - t[1]; L2 = dx * dx + dy * dy or 1
                    u = max(0, min(1, ((at[0] - t[0]) * dx + (at[1] - t[1]) * dy) / L2))
                    return math.hypot(at[0] - t[0] - u * dx, at[1] - t[1] - u * dy)
                nl = bd["layers"][min(dtr, key=dist)[5]]
                via3 = any(v[4] == dn and math.hypot(v[0] - at[0], v[1] - at[1]) <= 3 for v in bd["vias"])
                LY = ["F.Cu", "B.Cu"]; ly = bd["layers"][e["ly"]] if isinstance(e["ly"], int) else e["ly"]
                oo = {L_: obst(b, at, nrm, {me}, L_, clr) for L_ in LY}
                dd = {L_: obst(bd, at, nrm, {dn}, L_, clr) for L_ in LY}
                trk = lambda D: {L_: [o for o in D[L_] if o[2] == "t" and -WIN / 2 <= o[4] <= WIN / 2] for L_ in LY}
                ot, dt = trk(oo), trk(dd)
                n_o = {L_: len(ot[L_]) for L_ in LY}; n_d = {L_: len(dt[L_]) for L_ in LY}
                sl = max(LY, key=lambda L_: n_o[L_]); dl = max(LY, key=lambda L_: n_d[L_])
                names_o = {o[3] for L_ in LY for o in ot[L_]}; names_d = {o[3] for L_ in LY for o in dt[L_]}
                oursonly = sorted(names_o - names_d)
                dlayer_of = {}
                for L_ in LY:
                    for o in dt[L_]: dlayer_of.setdefault(o[3], L_)
                gap_o = {L_: gaps(oo[L_]) for L_ in LY}; gap_d = {L_: gaps(dd[L_]) for L_ in LY}
                d_wmed = stats([(o[4], o[1] - o[0] - 2 * clr, o[3]) for o in dt[ly]])["w_med"] or w
                h = w / 2
                mo = mitems(b, at, nrm, {me}, ly, h, clr); md = mitems(bd, at, nrm, {dn}, ly, h, clr)
                other = [x for x in LY if x != ly][0]
                mo_ot = mitems(b, at, nrm, {me}, other, h, clr)
                g_o_f, g_d_f = fit_of(mo), fit_of(md)
                g_pitch_f = fit_of(mitems(b, at, nrm, {me}, ly, h, clr, wset=d_wmed))
                g_split_f = fit_of([x for x in mo if not (x[0] == "t" and x[1] in dlayer_of and dlayer_of[x[1]] != ly)] +
                                   [x for x in mo_ot if x[0] == "t" and x[1] in dlayer_of and dlayer_of[x[1]] == ly])
                g_only_f = fit_of([x for x in mo if not (x[0] == "t" and x[1] in oursonly)])
                g_pitch, g_split, g_only = (g_pitch_f["run"], 0, g_pitch_f["off"]), (g_split_f["run"], 0, g_split_f["off"]), (g_only_f["run"], 0, g_only_f["off"])
                g_o, g_d = (g_o_f['run'], 0, g_o_f['off']), (g_d_f['run'], 0, g_d_f['off'])
                away = {}
                for nm in oursonly:
                    ds = [t for t in bd["tracks"] if bd["nets"][t[6]] == nm]
                    away[nm] = round(min(map(dist, ds)), 1) if ds else "absent"
                so, sd = stats([(o[4], o[1] - o[0] - 2 * clr, o[3]) for o in ot[sl]]), stats([(o[4], o[1] - o[0] - 2 * clr, o[3]) for o in dt[sl]])
                sd2 = stats([(o[4], o[1] - o[0] - 2 * clr, o[3]) for o in dt[dl]])
                wider = (so["w_med"] or 0) - (sd["w_med"] or 0) > 0.01
                spaced = (so["c2c_med"] is not None and sd["c2c_med"] is not None and so["c2c_med"] - sd["c2c_med"] >= 0.1)
                nt_d = sum(n_d.values()); share = max(n_d.values()) / nt_d if nt_d else 0
                d_one = nt_d > 0 and share >= 0.8 and min(n_o.values()) >= 2
                rec["stations"].append({
                    "at": [round(at[0], 2), round(at[1], 2)], "label": e["label"], "path_layer": ly, "stack_layer_ours": sl, "stack_layer_des": dl,
                    "des_open_net_layer": nl, "des_open_via_3mm": via3, "ours_tracks": n_o, "des_tracks": n_d,
                    "ours": so, "des": sd, "wider": wider, "spaced": spaced, "layer_other": nl != sl, "des_one_layer_ours_both": d_one,
                    "need": w, "gap": {"ours": g_o, "designer": g_d, "pitch": g_pitch, "split": g_split, "only_removed": g_only},
                    "ours_only": oursonly, "ours_only_away_mm": away,
                    "fit": {"ours": g_o_f["fit"], "designer": g_d_f["fit"], "pitch": g_pitch_f["fit"], "split": g_split_f["fit"], "only": g_only_f["fit"]},
                    "gain_mm": {"pitch": round(g_pitch[0] - g_o[0], 2), "split": round(g_split[0] - g_o[0], 2), "only": round(g_only[0] - g_o[0], 2)}})
            out.append(rec)
    json.dump({"global": glob, "rows": out, "excluded": EXCL}, open(OUT / "table2.json", "w"), indent=1)

    def cnt(run, fn): return sum(1 for r in out if r["run"] == run and r["stations"] and fn(r["stations"][0]))
    def cnt4(run, fn): return sum(sum(1 for s in r["stations"] if fn(s)) for r in out if r["run"] == run), sum(len(r["stations"]) for r in out if r["run"] == run)
    C = {}
    for run in (1, 2):
        C[run] = {"rows": sum(1 for r in out if r["run"] == run),
                  "PITCH": cnt(run, lambda s: s["wider"] or s["spaced"]), "PITCH_wider": cnt(run, lambda s: s["wider"]), "PITCH_spaced": cnt(run, lambda s: s["spaced"]),
                  "LAYER": cnt(run, lambda s: s["layer_other"] or s["des_one_layer_ours_both"]), "LAYER_other": cnt(run, lambda s: s["layer_other"]),
                  "LAYER_split": cnt(run, lambda s: s["des_one_layer_ours_both"]),
                  "OURS_ONLY_fit": cnt(run, lambda s: s["fit"]["only"]), "pitch_fit": cnt(run, lambda s: s["fit"]["pitch"]), "split_fit": cnt(run, lambda s: s["fit"]["split"]),
                  "ours_fit": cnt(run, lambda s: s["fit"]["ours"]), "designer_fit": cnt(run, lambda s: s["fit"]["designer"]),
                  "all4_only_fit(of stations)": cnt4(run, lambda s: s["fit"]["only"]), "all4_ours_fit": cnt4(run, lambda s: s["fit"]["ours"])}
    br = [k for k in ("PITCH", "LAYER") if C[1][k] >= 4] + (["OURS-ONLY"] if C[1]["OURS_ONLY_fit"] >= 4 else [])
    word = "+".join(br) if br else "NONE"
    L = ["# E546 step 2 report (informational)", f"global: {glob}", "gap = free-run length (mm) of open-track centres around the designer path point (0 = blocked, off = distance to nearest free centre) on the path layer after clearance-expanded tracks/vias/pads; need = open track width", "",
         "| run | net | station | tracks o v d (F/B) | stack layer o/d | des open-net layer (via<=3mm) | w med o/d | c2c med o/d | gap ours/des/pitch/split/only (need) | ours-only (mm away) |", "|--|--|--|--|--|--|--|--|--|--|"]
    for r in out:
        for i, s in enumerate(r["stations"]):
            g = s["gap"]; ot_, dt_ = s["ours_tracks"], s["des_tracks"]
            L.append(f"| t{r['run']} | {r['net']}{'*' if i == 0 else ''} | {s['at']} {s['label']} {s['path_layer']} | {ot_['F.Cu']}/{ot_['B.Cu']} v {dt_['F.Cu']}/{dt_['B.Cu']} | {s['stack_layer_ours']}/{s['stack_layer_des']} | {s['des_open_net_layer']} ({s['des_open_via_3mm']}) | {s['ours']['w_med']}/{s['des']['w_med']} | {s['ours']['c2c_med']}/{s['des']['c2c_med']} | {g['ours'][0]}(off {g['ours'][2]})/{g['designer'][0]}/{g['pitch'][0]}/{g['split'][0]}/{g['only_removed'][0]} ({s['need']}) | {s['ours_only']} {s['ours_only_away_mm']} |")
    (OUT / "report2.md").write_text("\n".join(L) + "\n")
    (OUT / "call2.md").write_text(f"{word}\n# E546 step 2 call (informational), worst station per row, 6 designer-path rows\n" + "\n".join(f"t{k}: {v}" for k, v in C.items()) + f"\nglobal: {glob}\nexcluded rows (not counted): {EXCL}\nTable: report2.md, table2.json.\n")
    print(word, json.dumps(C)); print(glob)


main()
