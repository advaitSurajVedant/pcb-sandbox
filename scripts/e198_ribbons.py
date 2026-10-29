"""E198 measure (run with /usr/bin/python3): side-by-side wire groups out of karabas-nano's long pin rows, ours vs designer's.
usage: python3 scripts/e198_ribbons.py   -> runs/builder/e198/ribbons.json, short summary printed.
Wire of a pad: same-net tracks walked from the pad centre (<= 20 mm, first branch taken, stops at a via).
Adjacent row pins (sorted along the row) are side by side while, at equal path length from the pad, both wires are on
one layer and their centres are <= max(2*(clearance+width), pitch+0.1) mm apart; the length is the first run from the pad.
Group = chain of 3+ adjacent pins whose consecutive pairs stay side by side >= 1 mm."""
import json
import math
from pathlib import Path

import pcbnew

R = Path(__file__).resolve().parents[1]
W = R / "runs/builder/e197"
OUT = R / "runs/builder/e198"
MM = 1e6
STEP = 0.1


def load(path):
    b = pcbnew.LoadBoard(str(path))
    tr = []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            tr.append((t.GetStart().x / MM, t.GetStart().y / MM, t.GetEnd().x / MM, t.GetEnd().y / MM, t.GetNetname(), t.GetLayer()))
    return tr


def near(a, b, tol=0.06):
    return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol


def walk(tr, pt, net, cap=20.0):
    """list of (layer, [points]) sampled every STEP along the wire; None if no wire."""
    used = set()
    cur = pt
    pts, lays = [pt], []
    total = 0.0
    while total < cap:
        nxt = None
        for i, s in enumerate(tr):
            if i in used or s[4] != net:
                continue
            for a, b in (((s[0], s[1]), (s[2], s[3])), ((s[2], s[3]), (s[0], s[1]))):
                if near(a, cur) and math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-6:
                    nxt = (i, b, s[5])
                    break
            if nxt:
                break
        if not nxt:
            break
        used.add(nxt[0])
        a, b, lay = cur, nxt[1], nxt[2]
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        k = max(1, int(n / STEP))
        for j in range(1, k + 1):
            pts.append((a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k))
            lays.append(lay)
        total += n
        cur = b
    return (pts, lays) if lays else None


def pair_len(w1, w2, thr):
    if not w1 or not w2:
        return 0.0
    n = min(len(w1[1]), len(w2[1]))
    k = 0
    while k < n and w1[1][k] == w2[1][k] and math.hypot(w1[0][k + 1][0] - w2[0][k + 1][0], w1[0][k + 1][1] - w2[0][k + 1][1]) <= thr:
        k += 1
    return k * STEP


def measure(rows, tr, rules):
    res = []
    for r in rows:
        ax = 0 if r["axis"] == "x" else 1  # sort along the row
        pads = sorted(r["pads"], key=lambda p: (p["x"], p["y"])[ax])
        thr = max(2 * (rules["clearance_mm"] + rules["default_width_mm"]), r["pitch_mm"] + 0.1)
        ws = [walk(tr, (p["x"], p["y"]), p["net"]) for p in pads]
        pl = [pair_len(ws[i], ws[i + 1], thr) for i in range(len(pads) - 1)]
        groups, cur = [], [0]
        for i, L in enumerate(pl):
            if L >= 1.0:
                cur.append(i + 1)
            else:
                groups.append(cur)
                cur = [i + 1]
        groups.append(cur)
        groups = [g for g in groups if len(g) >= 3]
        glen = [sorted(pl[i] for i in g[:-1])[len(g[:-1]) // 2] for g in groups]
        res.append(dict(footprint=r["footprint"], dir=r["dir"], pins=len(pads), wired=sum(1 for w in ws if w),
                        groups=[[pads[i]["net"] for i in g] for g in groups], group_len_mm=[round(x, 2) for x in glen],
                        wires_in_groups=sum(len(g) for g in groups),
                        sum_len=round(sum(l * len(g) for l, g in zip(glen, groups)), 2)))
    return res


def main():
    raw = json.load(open(W / "stubs_raw.json"))
    rows, rules = raw["rows"], raw["rules"]
    au = json.load(open(R / "runs/autopsy/fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB.json"))
    out = {}
    for name in ("designer", "ours"):
        out[name] = measure(rows, load(W / f"{name}.kicad_pcb"), rules)
    tot = {}
    for name, rs in out.items():
        wig = sum(r["wires_in_groups"] for r in rs)
        tot[name] = dict(wired=sum(r["wired"] for r in rs), wires_in_groups=wig, groups=sum(len(r["groups"]) for r in rs),
                         mean_len_mm=round(sum(r["sum_len"] for r in rs) / max(wig, 1), 2))
    dgroups = [set(g) for r in out["designer"] for g in r["groups"]]
    ogroups = [set(g) for r in out["ours"] for g in r["groups"]]
    # order test: nets of top bundles (autopsy keeps only the top ones) vs designer groups
    tb = au["via_plan"]["top_bundles"]
    bn = {n for b in tb for n in b["nets"]}
    rownets = {p["net"] for r in rows for p in r["pads"]}
    dn = set().union(*dgroups) if dgroups else set()
    pred = bn & rownets
    tp = len(pred & dn)
    order = dict(pred_row_nets=len(pred), designer_group_nets=len(dn), precision=round(tp / max(len(pred), 1), 2),
                 recall=round(tp / max(len(dn), 1), 2), note="top_bundles only")
    # blocked opens
    per = []
    for o in [o for o in au["list"] if o["class"] == "wires"]:
        hit = []
        for b in o["blockers"]:
            for g in dgroups:
                if b in g:
                    og = [x for x in ogroups if b in x]
                    if not og or len(g & og[0]) < len(g) / 2:
                        hit.append(b)
                    break
        per.append(dict(net=o["net"], blockers=o["blockers"], in_designer_group_split_by_us=hit))
    n_hit = sum(1 for p in per if p["in_designer_group_split_by_us"])
    ratio = tot["designer"]["mean_len_mm"] / max(tot["ours"]["mean_len_mm"], 1e-9)
    go = ratio >= 2 and n_hit >= 5
    summ = dict(totals=tot, length_ratio=round(ratio, 2), order_test=order, blocked_opens=len(per), blocked_with_split_group_blocker=n_hit, GO=go)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ribbons.json").write_text(json.dumps(dict(summary=summ, rows=out, blocked=per), indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
