"""E285 step 1: plain geometric rules vs the E284 weave gate. Writes runs/builder/e285/s1.{json,md}."""
import json, math, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sp = importlib.util.spec_from_file_location("ap", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(sp)
sp.loader.exec_module(ap)
NAMES = {"srambo": "pcbench__srambo_1_srambo_1", "karabas": "pcbench__karabas-nano_karabas-nano-revB"}


def cross(p1, p2, p3, p4):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < 0 and o(p3, p4, p1) * o(p3, p4, p2) < 0


def cen(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


rows = []
for pre, name in NAMES.items():
    alone = ROOT / "runs/builder/e279/d" / pre / "on/alone_in.kicad_pcb"
    gate = json.load(open(ROOT / "runs/builder/e284" / (pre + "_gate.json")))
    des = ap._designer(ROOT, name)
    rep = ap.bundles_only(str(alone), designer_path=str(des))
    bi = ap.parse_board(alone)
    found = ap.find_bundles(bi, str(alone), ap.ratsnest(bi, max_pads=5000))
    keys = list(gate.keys())
    assert len(keys) == len(found) == len(rep["list"]), (len(keys), len(found), len(rep["list"]))
    spn = [(cen(f["ends_a"]), cen(f["ends_b"])) for f in found]
    for i, (f, r) in enumerate(zip(found, rep["list"])):
        g = gate[keys[i]]
        if not g["lanes"]:
            continue
        pit = min(f["pitch_a"], f["pitch_b"])
        nb = 0
        for j, h in enumerate(found):
            if j == i:
                continue
            for pa, pb, ea, eb in ((f["a"], h["a"], f["ends_a"], h["ends_a"]), (f["a"], h["b"], f["ends_a"], h["ends_b"]),
                                   (f["b"], h["a"], f["ends_b"], h["ends_a"]), (f["b"], h["b"], f["ends_b"], h["ends_b"])):
                if pa == pb and min(math.hypot(p[0] - q[0], p[1] - q[1]) for p in ea for q in eb) <= 3 * pit + 1e-6:
                    nb += 1
                    break
        nc = sum(1 for j in range(len(found)) if j != i and cross(spn[i][0], spn[i][1], spn[j][0], spn[j][1]))
        L = math.hypot(spn[i][0][0] - spn[i][1][0], spn[i][0][1] - spn[i][1][1])
        rows.append({"board": pre, "bundle": keys[i], "label": bool(g["marked"]), "wires": f["wires"], "pitch": pit,
                     "span": round(L, 1), "nbr": nb, "cross": nc, "mm": r.get("designer_mm", 0.0)})
feat = ["wires", "pitch", "span", "nbr", "cross"]


def f1(pred, rs):
    def w(r):
        return max(r["mm"], 0.01)
    tp = sum(w(r) for r, p in zip(rs, pred) if p and r["label"])
    fp = sum(w(r) for r, p in zip(rs, pred) if p and not r["label"])
    fn = sum(w(r) for r, p in zip(rs, pred) if not p and r["label"])
    return round(2 * tp / (2 * tp + fp + fn), 3) if tp else 0.0


rules = {"R1 nbr>=1": lambda r: r["nbr"] >= 1, "R2 cross>=1": lambda r: r["cross"] >= 1,
         "R3 R1|R2": lambda r: r["nbr"] >= 1 or r["cross"] >= 1}
for ft in feat:
    best = max(((f1([r[ft] >= t for r in rows], rows), t) for t in sorted({r[ft] for r in rows})), default=(0, 0))
    rules["best %s>=%s" % (ft, best[1])] = (lambda ft, t: lambda r: r[ft] >= t)(ft, best[1])
out = {}
for nm, fn in rules.items():
    out[nm] = {"pooled": f1([fn(r) for r in rows], rows)}
    for b in NAMES:
        rb = [r for r in rows if r["board"] == b]
        out[nm][b] = f1([fn(r) for r in rb], rb)
for r in rows:
    r["calls"] = {nm: bool(fn(r)) for nm, fn in rules.items()}
d = ROOT / "runs/builder/e285"
(d / "s1.json").write_text(json.dumps({"rules": out, "rows": rows}, indent=1))
md = ["# E285 step 1 (informational): plain rules vs E284 weave gate, mm-weighted F1 (weight = designer side-by-side mm)",
      "Bundles: those with lanes on the bundle-only boards (srambo %d, karabas %d); label = gate 'marked' (incl. intruders)." % (
          sum(r["board"] == "srambo" for r in rows), sum(r["board"] == "karabas" for r in rows)),
      "Labelled: %d marked of %d. 'best' thresholds are picked on these same rows (optimistic)." % (
          sum(r["label"] for r in rows), len(rows)),
      "| rule | pooled | srambo | karabas |", "|---|---|---|---|"]
md += ["| %s | %s | %s | %s |" % (nm, v["pooled"], v["srambo"], v["karabas"]) for nm, v in out.items()]
(d / "s1.md").write_text("\n".join(md) + "\n")
print("\n".join(md[2:]))
