"""E611 step 1 (offline, informational): per pin-to-pin leg re-lay. Nets where our vias exceed the designer's: cut the
copper into legs at its pads, rip legs that hold a via, re-lay each pad pair of the ripped leg on ONE layer (no via;
layer change only at a through-hole pad), neighbours fixed, own maze with hole clearance, DRC-gated.
Usage: uv run python scripts/e611_legs.py [board-substring ...]  -> runs/e611/step1.json, step1.md"""
from __future__ import annotations

import json
import math
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
os.environ["PCB_E571_HOLE_CLR"] = "1"
import importlib.util  # noqa: E402

import router.learn.viaspot.maze_finisher as MF  # noqa: E402
from router.fr_keepout import last_pass  # noqa: E402

sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(sp)
sp.loader.exec_module(A)

OUT = ROOT / "runs/e611"
OUT.mkdir(parents=True, exist_ok=True)
T1 = ROOT / "runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2"
BLOCK = re.compile(r"\n\t\((segment|via)\n(?:\t\t[^\n]*\n)*?\t\)(?=\n)|\n\t\((segment|via) [^\n]*\)(?=\n)")
NUM = r"(-?[\d.]+)"


def boards():
    res = []
    for name in ("Aleste-520EX_aleste", "karabas-nano_karabas-nano-revB", "kitspace_Control_20Board",
                 "mppt-2420-hc_mppt-2420-hc", "srambo_1_srambo_1", "tiny-8088_Computer"):
        d = T1 / ("pcbench__" + name) / "s0"
        res.append((name, d / "routed.kicad_pcb", d / "input.kicad_pcb", ROOT / "runs/fixtures" / name / "raw.kicad_pcb"))
    n = "P8000_WDC_Emulator_P8000_WDC_Emulator"
    res.insert(0, (n, ROOT / f"runs/e579/dev/{n}_r1_v74/routed.kicad_pcb",
                   ROOT / f"runs/suites/dev-v2-rs2/pcbench__{n}/input.kicad_pcb", ROOT / f"runs/fixtures/{n}/raw.kicad_pcb"))
    return res


def blocks_of(txt):
    """-> list of (kind, key, span text, uuid): key = ('t', x1,y1,x2,y2,layer,netid) or ('v', x, y, netid)"""
    out = []
    for m in BLOCK.finditer(txt):
        s = m.group(0)
        net = re.search(r"\(net (\d+)\)", s)
        u = re.search(r'\(uuid "([^"]+)"', s)
        if not net:
            continue
        nid = int(net.group(1))
        if (m.group(1) or m.group(2)) == "segment":
            a = re.search(r"\(start " + NUM + " " + NUM + r"\)", s)
            b = re.search(r"\(end " + NUM + " " + NUM + r"\)", s)
            L = re.search(r'\(layer "([^"]+)"\)', s)
            if a and b and L:
                out.append((m.start(), m.end(), ("t", round(float(a[1]), 4), round(float(a[2]), 4), round(float(b[1]), 4),
                                                round(float(b[2]), 4), L[1], nid), u[1] if u else ""))
        else:
            a = re.search(r"\(at " + NUM + " " + NUM + r"\)", s)
            if a:
                out.append((m.start(), m.end(), ("v", round(float(a[1]), 4), round(float(a[2]), 4), nid), u[1] if u else ""))
    return out


def strip_keys(txt, keys):
    """remove blocks whose key in keys; -> (text, [removed uuids])"""
    bl = blocks_of(txt)
    rm = [(s, e, u) for s, e, k, u in bl if k in keys]
    for s, e, _ in sorted(rm, reverse=True):
        txt = txt[:s] + txt[e:]
    return txt, [u for _, _, u in rm]


class UF:
    def __init__(self):
        self.p = {}

    def f(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def u(self, a, b):
        self.p[self.f(a)] = self.f(b)


def legs_of(rb, ni):
    """copper of net ni cut at pads -> list of legs {tracks, vias, pads}; pads join nothing."""
    tr = [t for t in rb["tracks"] if t[6] == ni]
    vi = [v for v in rb["vias"] if v[4] == ni]
    pads = [p for p in rb["pads"] if p[7] == ni]
    uf = UF()
    pt = {}
    for i, t in enumerate(tr):
        uf.f(("t", i))
        for e in ((t[0], t[1]), (t[2], t[3])):
            pt.setdefault((e, t[5]), []).append(("t", i))
    for j, v in enumerate(vi):
        uf.f(("v", j))
        for L in range(len(rb["layers"])):
            if v[5] & (1 << L):
                for k in pt.get(((v[0], v[1]), L), []):
                    uf.u(("v", j), k)
    for lst in pt.values():
        for k in lst[1:]:
            uf.u(lst[0], k)
    # a track endpoint may land on a via centre only approximately: also join by distance 0.02
    for j, v in enumerate(vi):
        for i, t in enumerate(tr):
            if v[5] & (1 << t[5]) and any(math.dist((v[0], v[1]), e) < 0.02 for e in ((t[0], t[1]), (t[2], t[3]))):
                uf.u(("v", j), ("t", i))
    comps = {}
    for it in list(uf.p):
        comps.setdefault(uf.f(it), []).append(it)
    legs = []
    for items in comps.values():
        ts = [tr[i] for k, i in items if k == "t"]
        vs = [vi[i] for k, i in items if k == "v"]
        touch = []
        for pi, p in enumerate(pads):
            r = max(p[2], p[3]) / 2 + 0.02
            for t in ts:
                if p[6] & (1 << t[5]) and any(math.dist((p[0], p[1]), e) <= r for e in ((t[0], t[1]), (t[2], t[3]))):
                    touch.append(pi)
                    break
            else:
                for v in vs:
                    if math.dist((p[0], p[1]), (v[0], v[1])) <= r:
                        touch.append(pi)
                        break
        legs.append({"tracks": ts, "vias": vs, "pads": [pads[i] for i in touch]})
    return legs


def mst(pts):
    n = len(pts)
    inn, edges = {0}, []
    while len(inn) < n:
        best = min((math.dist(pts[i], pts[j]), i, j) for i in inn for j in range(n) if j not in inn)
        edges.append((best[1], best[2]))
        inn.add(best[2])
    return edges


def th(p, nl):
    return bin(p[6]).count("1") >= 2


def run_board(name, routed, inp, designer):
    t0 = time.time()
    rb = A.parse_board(str(routed))
    des = A.parse_board(str(designer))
    nl = len(rb["layers"])
    ours, theirs = {}, {}
    for v in rb["vias"]:
        ours[v[4]] = ours.get(v[4], 0) + 1
    dn = {}
    for v in des["vias"]:
        dn[des["nets"][v[4]]] = dn.get(des["nets"][v[4]], 0) + 1
    cand = [(ni, c) for ni, c in ours.items() if rb["nets"][ni] and c > dn.get(rb["nets"][ni], 0)]
    pw = [(ni, c) for ni, c in cand if A._is_power(rb["nets"][ni])]
    cand = [(ni, c) for ni, c in cand if not A._is_power(rb["nets"][ni])]
    thn = [ni for ni, _ in cand if any(th(p, nl) for p in rb["pads"] if p[7] == ni)]
    row = {"board": name, "vias_ours": len(rb["vias"]), "designer_vias": len(des["vias"]),
           "nets_over": len(cand), "vias_on_over": sum(c for _, c in cand),
           "excess": sum(c - dn.get(rb["nets"][ni], 0) for ni, c in cand),
           "power_over_nets": len(pw), "power_over_vias": sum(c for _, c in pw),
           "nets_with_th_pad": len(thn), "vias_on_th_nets": sum(c for ni, c in cand if ni in thn)}
    # legs
    ripped = {}   # ni -> list of legs with vias and >=2 pads
    stats = {"legs_total": 0, "legs_via": 0, "legs_via_1pad": 0, "ends_both_th": 0, "ends_one_th": 0, "ends_none_th": 0}
    for ni, _ in cand:
        for lg in legs_of(rb, ni):
            stats["legs_total"] += 1
            if not lg["vias"]:
                continue
            stats["legs_via"] += 1
            if len(lg["pads"]) < 2:
                stats["legs_via_1pad"] += 1
                continue
            k = sum(th(p, nl) for p in lg["pads"])
            stats["ends_both_th" if k == len(lg["pads"]) else "ends_one_th" if k else "ends_none_th"] += 1
            ripped.setdefault(ni, []).append(lg)
    row.update(stats)
    row["vias_in_ripped"] = sum(len(lg["vias"]) for ls in ripped.values() for lg in ls)
    if not ripped:
        row["note"] = "no legs"
        return row
    txt = Path(routed).read_text()
    nid = {nm.replace('\\"', '"'): int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "((?:[^"\\]|\\.)*)"\)', txt, re.M)}
    nid_of = {ni: nid.get(rb["nets"][ni]) for ni in ripped}
    keys = set()
    for ni, ls in ripped.items():
        for lg in ls:
            for t in lg["tracks"]:
                keys.add(("t", t[0], t[1], t[2], t[3], rb["layers"][t[5]], nid_of[ni]))
            for v in lg["vias"]:
                keys.add(("v", v[0], v[1], nid_of[ni]))
    before, _, bt0 = last_pass._score(routed, inp)
    row["before"] = list(before)
    work = OUT / name
    work.mkdir(exist_ok=True)
    for ext in (".kicad_pro", ".kicad_dru"):
        for src in (routed, inp):
            if Path(src).with_suffix(ext).exists():
                (work / ("base" + ext)).write_bytes(Path(src).with_suffix(ext).read_bytes())
                break
    stripped, _ = strip_keys(txt, keys)
    base = work / "base.kicad_pcb"
    base.write_text(stripped)
    F = MF.Finisher(base, inp)
    blocked = {}
    laid = {}   # (ni, leg index) -> list of results
    nlegs_laid = 0
    nlegs_try = 0
    for ni, ls in ripped.items():
        n = rb["nets"][ni]
        k = F.idx.get(n)
        ws = sorted(t[4] for t in rb["tracks"] if t[6] == ni) or [0.25]
        w = math.ceil(ws[len(ws) // 2] * 1000 - 1e-6) / 1000
        for li, lg in enumerate(ls):
            nlegs_try += 1
            pads = lg["pads"]
            res_all, why = [], None
            for i, j in mst([(p[0], p[1]) for p in pads]):
                if not (pads[i][6] & pads[j][6]):
                    why = "SMD end (pads share no layer)"
                    break
                o = {"net": n, "a": (pads[i][0], pads[i][1]), "b": (pads[j][0], pads[j][1]), "width": w}
                try:
                    r = F.lay(o, None, via_cost=1e6)
                except Exception:  # noqa: BLE001
                    r = None
                if not r or r["vias"]:
                    why = "no path either layer"
                    break
                F.paint(k, r["w"], r["segs"], r["vias"])
                res_all.append(r)
            if why:
                blocked[why] = blocked.get(why, 0) + 1
                continue
            laid[(ni, li)] = res_all
            nlegs_laid += 1
    row["legs_tried"] = nlegs_try
    row["legs_laid_found"] = nlegs_laid
    row["blocked"] = blocked
    # gate: one net at a time dropped when its items are implicated
    new_lines = {}
    for (ni, li), rs in laid.items():
        ls_ = []
        for r in rs:
            a, b = MF.lines_for(F, nid, rb["nets"][ni], r)
            ls_ += a
        new_lines[(ni, li)] = ls_
    cfile = work / "cand.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if (work / ("base" + ext)).exists():
            (work / ("cand" + ext)).write_bytes((work / ("base" + ext)).read_bytes())
    keep, dropped = {}, 0
    after, bt1 = before, bt0
    for key in list(laid)[:40]:
        trial = list(keep) + [key]
        ks = set()
        for (ni, li) in trial:
            for t in ripped[ni][li]["tracks"]:
                ks.add(("t", t[0], t[1], t[2], t[3], rb["layers"][t[5]], nid_of[ni]))
            for v in ripped[ni][li]["vias"]:
                ks.add(("v", v[0], v[1], nid_of[ni]))
        t2, _ = strip_keys(txt, ks)
        i = t2.rstrip().rfind(")")
        cfile.write_text(t2[:i].rstrip("\n") + "\n" + "".join("".join(new_lines[k]) for k in trial) + ")\n")
        sc, _rep, bt = last_pass._score(cfile, inp)
        if sc[0] <= before[0] and sc[1] <= before[1] and sc[2] <= before[2] and not [t for t, c in bt.items() if c > bt0.get(t, 0)]:
            keep[key] = 1
            after, bt1 = sc, bt
        else:
            dropped += 1
            print("drop", key, sc, before, [(t, c, bt0.get(t, 0)) for t, c in bt.items() if c > bt0.get(t, 0)], flush=True)
    removed = sum(len(ripped[ni][li]["vias"]) for ni, li in keep)
    row.update(legs_kept=len(keep), legs_dropped_drc=dropped, vias_removed=removed,
               vias_before_on_nets=row["vias_on_over"], vias_after_on_nets=row["vias_on_over"] - removed,
               pct_removed=round(100 * removed / max(1, row["vias_on_over"]), 1),
               pct_of_excess=round(100 * removed / max(1, row["excess"]), 1),
               after=list(after) if after else None,
               new_opens=(after[0] - before[0]) if after else None, new_drc=(after[2] - before[2]) if after else None,
               new_types=sorted(t for t, c in (bt1 or {}).items() if c > bt0.get(t, 0)),
               seconds=round(time.time() - t0))
    return row


def main():
    sel = sys.argv[1:]
    rows = []
    for name, r, i, d in boards():
        if sel and not any(s in name for s in sel):
            continue
        try:
            row = run_board(name, r, i, d)
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            row = {"board": name, "error": repr(e)[:200]}
        (OUT / "rows").mkdir(exist_ok=True)
        (OUT / "rows" / (name + ".json")).write_text(json.dumps(row, indent=1))
        rows.append(row)
        print(json.dumps({k: row.get(k) for k in ("board", "nets_over", "nets_with_th_pad", "legs_via", "legs_laid_found", "legs_kept", "vias_removed", "pct_removed", "new_opens", "new_drc", "error")}), flush=True)
    if not sel:
        (OUT / "step1.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
