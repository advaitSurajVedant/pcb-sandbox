"""E275 step1: unequal-pitch bundles on designer boards (train+val splits only), fan-start label vs 45-degree rule.
usage: e275_fan.py [workers]  -> runs/builder/e275/rows.json, s1.md"""
import importlib.util, json, math, statistics as st, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, ".")
OUT = Path("runs/builder/e275")


def spacing(pts):
    d = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    return st.median(d) if d else 0.0


def one(n):
    try:
        spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
        A = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = A; spec.loader.exec_module(A)
        inp = Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb"
        bi = A.parse_board(inp)
        found = A.find_bundles(bi, str(inp), A.ratsnest(bi, max_pads=5000))
        if not found:
            return n, []
        raw = A.parse_board(Path("runs/fixtures/%s/raw.kicad_pcb" % n))
        by = A._segs_by_net(raw)
        rows = []
        for b in found:
            ea, eb = b["ends_a"], b["ends_b"]
            if len(ea) < 3 or len(set(map(tuple, ea))) < 3 or len(set(map(tuple, eb))) < 3:
                continue
            sa, sb = spacing(ea), spacing(eb)
            if min(sa, sb) < 0.2 or max(sa, sb) / min(sa, sb) < 1.5:
                continue
            wide, nar = (ea, eb) if sa > sb else (eb, ea)
            pw, pn = max(sa, sb), min(sa, sb)
            wc = (sum(p[0] for p in wide) / len(wide), sum(p[1] for p in wide) / len(wide))
            nc = (sum(p[0] for p in nar) / len(nar), sum(p[1] for p in nar) / len(nar))
            L = math.hypot(nc[0] - wc[0], nc[1] - wc[1])
            if L < 2.0:
                continue
            ux, uy = (nc[0] - wc[0]) / L, (nc[1] - wc[1]) / L
            vx, vy = -uy, ux
            nw = len(wide)
            span_w, span_n = pw * (nw - 1), pn * (nw - 1)
            rule = (span_w - span_n) / 2.0
            # per-net lateral offset profile by distance t from the wide row
            nb = int(L / 0.25) + 1
            prof = []
            for net in b["nets"]:
                bins = {}
                for s in by.get(net, ()):
                    ln = math.hypot(s[2] - s[0], s[3] - s[1])
                    k = max(1, int(ln / 0.2))
                    for i in range(k + 1):
                        x, y = s[0] + (s[2] - s[0]) * i / k, s[1] + (s[3] - s[1]) * i / k
                        t = (x - wc[0]) * ux + (y - wc[1]) * uy
                        o = (x - wc[0]) * vx + (y - wc[1]) * vy
                        if -0.5 <= t <= L + 0.5 and abs(o) < span_w + 4:
                            bins.setdefault(int(max(t, 0) / 0.25), []).append(o)
                prof.append({k: sum(v) / len(v) for k, v in bins.items()})
            if sum(1 for p in prof if len(p) > 0.5 * nb) < 0.8 * len(prof):
                continue                      # wires not laid along the chord: no clean label
            lim = max(1.25 * pn, pn + 0.3)
            gaps = []
            for k in range(nb):
                g = []
                for i in range(len(prof) - 1):
                    if k in prof[i] and k in prof[i + 1]:
                        g.append(abs(prof[i][k] - prof[i + 1][k]))
                gaps.append(st.median(g) if len(g) >= max(2, 0.5 * (len(prof) - 1)) else None)
            valid = [(k, g) for k, g in enumerate(gaps) if g is not None]
            if len(valid) < 0.5 * nb:
                continue
            # label: first t from the wide row where the wires are within lim (side by side) and stay so a while
            lab = None
            for k, g in valid:
                if g <= lim:
                    lab = k * 0.25
                    break
            if lab is None:
                continue
            kept = sum(1 for _k, g in valid if g <= lim) * 0.25
            rows.append({"board": n, "a": b["a"], "b": b["b"], "wires": nw, "pitch_wide": round(pw, 3),
                         "pitch_narrow": round(pn, 3), "row_dist": round(L, 2), "label": round(lab, 2),
                         "rule": round(rule, 2), "kept_mm": round(kept, 2), "kept_share": round(kept / L, 3)})
        return n, rows
    except Exception as e:
        return n, {"error": str(e)[:200]}


def q(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(p * len(v)))]


def stats(rs):
    if not rs:
        return "none"
    lab = [r["label"] for r in rs]
    err = [abs(r["label"] - r["rule"]) for r in rs]
    return "n=%d label med %.2f q1 %.2f q3 %.2f; rule MAE %.2f mm (bias rule-label %+.2f); kept share med %.2f" % (
        len(rs), st.median(lab), q(lab, .25), q(lab, .75), st.mean(err), st.mean(r["rule"] - r["label"] for r in rs),
        st.median(r["kept_share"] for r in rs))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    sp = json.load(open("runs/builder/e076/splits.json"))
    names = [n for k in ("train", "val") for n in sp[k] if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists()
             and (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]
    extra = ["karabas-nano_karabas-nano-revB", "srambo_1_srambo_1"]
    for e in extra:
        if e not in names:
            names.append(e)
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 16) as ex:
        res = dict(ex.map(one, names))
    err = [n for n, r in res.items() if isinstance(r, dict)]
    rows = [r for v in res.values() if isinstance(v, list) for r in v]
    json.dump(rows, open(OUT / "rows.json", "w"))
    trn = [r for r in rows if r["board"] not in extra]
    boards = len({r["board"] for r in trn})
    lines = ["# E275 step 1 (informational)", "boards scanned %d (errors %d), train+val only" % (len(names), len(err)),
             "unequal-pitch (>=1.5x) bundles with a clean label: %d from %d boards" % (len(trn), boards),
             "all: " + stats(trn), "wires>=8: " + stats([r for r in trn if r["wires"] >= 8])]
    for e in extra:
        lines.append("%s: %s" % (e, stats([r for r in rows if r["board"] == e])))
    for r in rows:
        if r["board"] in extra:
            lines.append("  %s-%s w=%d pw=%.2f pn=%.2f L=%.1f label=%.2f rule=%.2f" % (
                r["a"], r["b"], r["wires"], r["pitch_wide"], r["pitch_narrow"], r["row_dist"], r["label"], r["rule"]))
    (OUT / "s1.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:8]))
