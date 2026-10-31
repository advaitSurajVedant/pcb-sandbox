"""E257 part A: free-lane ceiling for leader-plus-offset copies on v40's clean boards. Informational.
Per bundle with A loss: leader = the bundle net with the longest v40 copper; each other net (follower) gets the leader's
chain offset by k*pitch (k = places apart in pin order, pitch = width + clearance) to the side its pin order gives.
Free mm = sample points (0.25 mm) of the offset lane clear of other nets' copper/pads/vias on the leader's layer.
'strict' counts other bundle members' v40 copper as blockers; 'open' ignores them (they would be replaced).
usage: uv run python scripts/e257_ceiling.py -> runs/builder/e257/ceiling.md"""
import json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e255_split as e5  # noqa: E402

ap = e5.ap
BOARDS = ["pcbench__srambo_1_srambo_1", "pcbench__kitspace_Control_20Board", "pcbench__tiny-8088_Computer",
          "pcbench__wavegen_waveform-generator", "pcbench__Thremal-Printer_thermal_printer"]
STEP, CELL = 0.25, 2.0


def build_index(b):
    """items per layer: (kind, net, geometry) in a grid."""
    g = {}
    def add(layer, net, x0, y0, x1, y1, item):
        for gx in range(int(x0 // CELL), int(x1 // CELL) + 1):
            for gy in range(int(y0 // CELL), int(y1 // CELL) + 1):
                g.setdefault((layer, gx, gy), []).append((net, item))
    for t in b["tracks"]:
        add(t[5], b["nets"][t[6]], min(t[0], t[2]) - t[4], min(t[1], t[3]) - t[4], max(t[0], t[2]) + t[4],
            max(t[1], t[3]) + t[4], ("s", t))
    for a in b["arcs"]:
        pass
    for v in b["vias"]:
        for li in range(len(b["layers"])):
            if v[5] >> li & 1:
                add(li, b["nets"][v[4]], v[0] - v[2], v[1] - v[2], v[0] + v[2], v[1] + v[2], ("c", (v[0], v[1], v[2] / 2)))
    for p in b["pads"]:
        r = max(p[2], p[3]) / 2
        for li in range(len(b["layers"])):
            if p[6] >> li & 1:
                add(li, b["nets"][p[7]], p[0] - r, p[1] - r, p[0] + r, p[1] + r, ("c", (p[0], p[1], r)))
    return g


def clear_at(g, layer, x, y, hw, clr, net, ignore):
    for o_net, (k, d) in g.get((layer, int(x // CELL), int(y // CELL)), ()):
        if o_net == net:
            continue
        if k == "s":
            dist = ap._pt_seg(x, y, d) - d[4] / 2
            who = o_net
        else:
            dist = math.hypot(x - d[0], y - d[1]) - d[2]
            who = o_net
        if dist < hw + clr:
            if who in ignore and who:
                return "member"
            return "other"
    return None


def walk(segs, start):
    """order segs of one layer-chain from the endpoint nearest start; returns oriented list."""
    left = list(segs)
    out, cur = [], start
    while left:
        i = min(range(len(left)), key=lambda j: min(math.hypot(left[j][0] - cur[0], left[j][1] - cur[1]),
                                                     math.hypot(left[j][2] - cur[0], left[j][3] - cur[1])))
        s = left.pop(i)
        if math.hypot(s[0] - cur[0], s[1] - cur[1]) > math.hypot(s[2] - cur[0], s[3] - cur[1]):
            s = (s[2], s[3], s[0], s[1]) + tuple(s[4:])
        out.append(s)
        cur = (s[2], s[3])
    return out


def board(name):
    d = e5.RUN / name / "s0"
    inp, rt = d / "input.kicad_pcb", d / "routed.kicad_pcb"
    bi = ap.parse_board(inp)
    bundles = ap.find_bundles(bi, str(inp), ap.ratsnest(bi, max_pads=5000))
    b = ap.parse_board(rt)
    rules = ap.board_rules(str(inp), routed=b)
    clr = rules["clearance"]
    g = build_index(b)
    sb = ap._segs_by_net(b)
    res = e5.run(name)
    owner = {}
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    rows = []
    for i, bd in enumerate(bundles):
        rr = res["rows"][i]
        A = rr["A"]
        if A <= 0:
            continue
        nets = [n for n in bd["nets"] if owner[n] == i]
        lens = {n: sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in sb.get(n, [])) for n in nets}
        if not nets or max(lens.values()) < 1:
            continue
        lead = max(nets, key=lambda n: lens[n])
        li = nets.index(lead)
        ia = bd["nets"].index(lead)
        ea = bd["ends_a"][min(ia, len(bd["ends_a"]) - 1)]
        eb = bd["ends_b"][min(ia, len(bd["ends_b"]) - 1)]
        ax, ay = eb[0] - ea[0], eb[1] - ea[1]
        free = {"open": 0.0, "strict": 0.0}
        blocked = {"member": 0.0, "other": 0.0}
        total = 0.0
        for layer in set(s[5] for s in sb[lead]):
            chain = walk([s for s in sb[lead] if s[5] == layer], ea)
            for fol in nets:
                if fol == lead:
                    continue
                k = abs(nets.index(fol) - li)
                # side from pin order along part a: which side of the a->b axis the follower's pins lie
                fa = bd["ends_a"][bd["nets"].index(fol)] if bd["nets"].index(fol) < len(bd["ends_a"]) else ea
                side = 1.0 if (ax * (fa[1] - ea[1]) - ay * (fa[0] - ea[0])) > 0 else -1.0
                w = rules["widths"].get(fol, rules["default_width"])
                off = k * (w + clr)
                members = set(nets) - {fol}
                for s in chain:
                    L = math.hypot(s[2] - s[0], s[3] - s[1])
                    if L < 1e-6:
                        continue
                    ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
                    nx, ny = -uy * side, ux * side
                    n = max(1, int(L / STEP))
                    for q in range(n):
                        t = (q + 0.5) / n
                        x, y = s[0] + ux * L * t + nx * off, s[1] + uy * L * t + ny * off
                        r = clear_at(g, layer, x, y, w / 2, clr, fol, members)
                        total += L / n
                        if r is None:
                            free["open"] += L / n
                            free["strict"] += L / n
                        elif r == "member":
                            free["open"] += L / n
                            blocked["member"] += L / n
                        else:
                            blocked["other"] += L / n
        rows.append({"a": bd["a"], "b": bd["b"], "wires": bd["wires"], "A": A, "total": total, "free_open": free["open"],
                     "free_strict": free["strict"], "bl_member": blocked["member"], "bl_other": blocked["other"],
                     "cap_open": min(A, free["open"]), "cap_strict": min(A, free["strict"])})
    return {"board": name, "rows": rows}


if __name__ == "__main__":
    out = ROOT / "runs/builder/e257"
    out.mkdir(parents=True, exist_ok=True)
    lines = ["# E257 part A: free-lane ceiling (informational)", "",
             "| board | bundles w/ A | A loss mm | lane mm | free (members ignored) | free strict | blocked by member | blocked by other net | cap(A) open | cap(A) strict |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    T = dict(A=0, total=0, free_open=0, free_strict=0, bl_member=0, bl_other=0, cap_open=0, cap_strict=0)
    for nme in BOARDS:
        r = board(nme)
        (out / (nme + ".json")).write_text(json.dumps(r))
        s = {k: sum(x[k] for x in r["rows"]) for k in T}
        for k in T:
            T[k] += s[k]
        lines.append(f"| {nme.replace('pcbench__', '')[:28]} | {len(r['rows'])} | " + " | ".join(f"{s[k]:.0f}" for k in T) + " |")
    lines += ["", "TOTAL " + json.dumps({k: round(v) for k, v in T.items()}), "stop line: cap(A) sum under 400 -> skip part B"]
    (out / "ceiling.md").write_text("\n".join(lines))
    print(json.dumps({k: round(v) for k, v in T.items()}))
