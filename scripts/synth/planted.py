"""Planted-solution synthetic boards, levels L0-L2 (ref 1.4, 4.1). Solvable by construction.

Method: generate footprints (small pad groups, 1.27 or 2.54 mm pitch) on a 0.635 mm routing grid, assign pads to
nets, then plant the copper with grid A* (orthogonal tracks; vias on L2) under a clearance model that is conservative
for the fab rule set (0.15 mm track and clearance, via 0.6/0.3 mm). The planted copper is reference.kicad_pcb; the
input is scripts/strip_board.py(reference). Same seed => byte-identical files (all randomness from random.Random(seed)).
Footprints are placed before routing (not routes before pads); every net is then routed, so the guarantee is the same.

Levels: L0 one copper layer, 5-10 two-pin nets, SMD pads, no vias. L1 one layer, 3-6 nets of 3-4 pads, plus
no-net obstacle pads. L2 two layers, 4-10 nets of 2-3 pads (8-21 pads), through-hole pads, vias.
KiCad 9 file text is written directly (no pcbnew). KiCad 9 cannot load an F.Cu-only board ("Failed to load board"),
so L0/L1 declare 2 copper layers and plant on F.Cu only (SMD pads on F.Cu); the manifest copper_layers says 2.

CLI: python3 scripts/synth/planted.py --level L0|L1|L2|all --n N --seed S [--out data/boards] [--no-manifest]
Boards get seeds S..S+N-1; ids synth-L<k>-<seed>. Prints one JSON summary line.
"""
from __future__ import annotations

import argparse
import heapq
import json
import random
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

G = 0.635            # routing grid pitch, mm (1.27/2 = 2.54/4)
TRACK, VIA_D, VIA_DRILL = 0.15, 0.6, 0.3
FAMILY = "synth-planted-v0"
OX, OY = 100.0, 100.0
VIA_COST, TURN_COST = 6.0, 0.4


class Fail(Exception):
    pass


def _uid(rng: random.Random) -> str:
    return str(uuid.UUID(int=rng.getrandbits(128), version=4))


def _f(v: float) -> str:
    return f"{v:.4f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- level parameters
def params(level: str, rng: random.Random) -> dict:
    if level == "L0":
        return dict(layers=1, nets=rng.randint(5, 10), size=lambda: rng.randint(30, 38), obstacles=0,
                    pins=lambda: 2, maxfp=2)
    if level == "L1":
        return dict(layers=1, nets=rng.randint(3, 6), size=lambda: rng.randint(48, 58),
                    obstacles=rng.randint(3, 6), pins=lambda: rng.randint(3, 4), maxfp=4)
    if level == "L2":
        return dict(layers=2, nets=rng.randint(4, 10), size=lambda: rng.randint(32, 42), obstacles=0,
                    pins=lambda: rng.choice([2, 2, 3]), maxfp=3)
    if level == "L3":   # dense two-layer (pcb-7nx): 16-30 nets of 2-5 pads, no-net obstacle pads
        return dict(layers=2, nets=rng.randint(16, 30), size=lambda: rng.randint(*L3_SIZE),
                    obstacles=rng.randint(3, 8), pins=lambda: rng.choice([2, 2, 3, 3, 4, 5]), maxfp=4)
    raise ValueError(level)


L3_SIZE = (64, 76)   # grid cells per side (0.635 mm each). (46, 54) plants only 13/20 seeds and fr-keepout
#                      still solves it clean in ~8 s, so density alone does not make L3 harder (pcb-7nx)


# ---------------------------------------------------------------- placement
def place(rng, P, nx, ny, maxfp, n_obst, min_gap=3):
    """Footprints: list of dict(pads=[(ix,iy)...]); all pad cells of different footprints >= min_gap apart.
    The last n_obst footprints are single-pad obstacles."""
    sizes, left = [], P
    while left > 0:
        k = min(left, rng.choice([x for x in (1, 2, 2, 3, 4) if x <= maxfp]))
        sizes.append(k)
        left -= k
    sizes += [1] * n_obst
    margin = 3
    fps, taken = [], []
    for k in sizes:
        for _ in range(400):
            pitch = rng.choice([2, 4])
            horiz = rng.random() < 0.5
            span = (k - 1) * pitch
            wx, wy = (span, 0) if horiz else (0, span)
            if nx - 2 * margin - wx < 1 or ny - 2 * margin - wy < 1:
                continue
            x0 = margin + rng.randrange(nx - 2 * margin - wx)
            y0 = margin + rng.randrange(ny - 2 * margin - wy)
            cells = [(x0 + (i * pitch if horiz else 0), y0 + (0 if horiz else i * pitch)) for i in range(k)]
            if all(max(abs(a - c), abs(b - d)) >= min_gap for a, b in cells for c, d in taken):
                fps.append({"pads": cells, "pitch": pitch, "horiz": horiz})
                taken += cells
                break
        else:
            raise Fail("placement")
    return fps


# ---------------------------------------------------------------- routing
def route(rng, nx, ny, layers, pad_net, nets):
    """pad_net: {cell: net or None (obstacle)}. Returns {net: (edges, vias)} or raises Fail."""
    pad_block: dict = {}   # cell -> the only net allowed there (-1 = nobody)
    for c, n in pad_net.items():
        x, y = c
        want = -1 if n is None else n
        for d in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            k = (x + d[0], y + d[1])
            pad_block[k] = want if pad_block.get(k, want) == want else -1
    pad_cells = set(pad_net)
    tht = layers == 2
    owner = [dict() for _ in range(layers)]
    viacells: dict = {}
    noise = {(l, x, y): 1.0 + 0.5 * rng.random() for l in range(layers) for x in range(nx) for y in range(ny)}
    order = list(nets)
    rng.shuffle(order)
    result = {}

    def free(l, c, n):
        x, y = c
        if not (0 <= x < nx and 0 <= y < ny):
            return False
        if owner[l].get(c, n) != n:
            return False
        return pad_block.get(c, n) == n

    def via_ok(c, n):
        x, y = c
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (x + dx, y + dy) in pad_cells:
                    return False
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if viacells.get((x + d[0], y + d[1]), n) != n:
                return False
        return all(free(l, c, n) for l in range(layers))

    for n in order:
        pads = sorted(c for c, m in pad_net.items() if m == n)
        rng.shuffle(pads)
        lay = range(layers) if tht else [0]
        tree = {(l, *pads[0]) for l in lay}
        edges, vias = set(), set()
        for tgt in pads[1:]:
            goals = {(l, *tgt) for l in lay}
            if goals & tree:
                continue
            dist, prev, h, cnt = {}, {}, [], 0
            for s in tree:
                dist[(s, -1)] = 0.0
                heapq.heappush(h, (0.0, cnt, s, -1))
                cnt += 1
            end = None
            while h:
                d, _, s, dr = heapq.heappop(h)
                if dist.get((s, dr), 1e18) < d:
                    continue
                if s in goals:
                    end = (s, dr)
                    break
                l, x, y = s
                for ndr, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
                    c = (x + dx, y + dy)
                    if not free(l, c, n):
                        continue
                    ns = (l, *c)
                    nd = d + noise[ns] + (TURN_COST if dr >= 0 and dr != ndr else 0.0)
                    if nd < dist.get((ns, ndr), 1e18):
                        dist[(ns, ndr)] = nd
                        prev[(ns, ndr)] = (s, dr)
                        heapq.heappush(h, (nd, cnt, ns, ndr))
                        cnt += 1
                if layers == 2 and via_ok((x, y), n):
                    ns = (1 - l, x, y)
                    nd = d + VIA_COST
                    if nd < dist.get((ns, -1), 1e18):
                        dist[(ns, -1)] = nd
                        prev[(ns, -1)] = (s, dr)
                        heapq.heappush(h, (nd, cnt, ns, -1))
                        cnt += 1
            if end is None:
                raise Fail(f"net {n}")
            cur = end
            while cur in prev:
                p = prev[cur]
                s, ps = cur[0], p[0]
                tree.add(s)
                tree.add(ps)
                if ps[0] != s[0]:
                    vias.add(s[1:])
                else:
                    edges.add(tuple(sorted((ps, s))))
                cur = p
            for (l, x, y) in tree:
                owner[l][(x, y)] = n
            for v in vias:
                viacells[v] = n
        result[n] = (edges, vias)
    return result


def segments(edges, vias, pad_cells):
    """Merge unit edges into straight runs, splitting at junctions, turns, vias and pad cells."""
    adj: dict = {}
    for a, b in edges:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    def brk(n):
        l, x, y = n
        nb = adj[n]
        if len(nb) != 2 or (x, y) in vias or (x, y) in pad_cells:
            return True
        a, b = nb
        return not (a[1] == b[1] or a[2] == b[2])

    out, seen = [], set()
    for n in sorted(adj):
        if not brk(n):
            continue
        for m in sorted(adj[n]):
            if (n, m) in seen:
                continue
            path, prev, cur = [n], n, m
            while True:
                path.append(cur)
                if brk(cur):
                    break
                nxt = [q for q in adj[cur] if q != prev][0]
                prev, cur = cur, nxt
            seen.add((n, m))
            seen.add((path[-1], path[-2]))
            out.append((path[0], path[-1], len(path) - 1))
    return out


# ---------------------------------------------------------------- KiCad text
def pcb_text(rng, layers, nx, ny, fps, pad_net, nets, planted):
    tht = layers == 2
    px = lambda i: OX + i * G
    py = lambda j: OY + j * G
    netname = {n: f"N{n}" for n in nets}
    L = ["(kicad_pcb", "\t(version 20241229)", '\t(generator "synth_planted")', '\t(generator_version "9.0")',
         "\t(general", "\t\t(thickness 1.6)", "\t\t(legacy_teardrops no)", "\t)", '\t(paper "A4")', "\t(layers",
         '\t\t(0 "F.Cu" signal)']
    L.append('\t\t(2 "B.Cu" signal)')   # KiCad 9 fails to load F.Cu-only boards: 1-layer levels declare 2, plant on F.Cu
    for i, nm in ((13, "F.Paste"), (15, "B.Paste"), (5, "F.SilkS"), (7, "B.SilkS"), (1, "F.Mask"), (3, "B.Mask"),
                  (25, "Edge.Cuts"), (31, "F.CrtYd"), (29, "B.CrtYd")):
        L.append(f'\t\t({i} "{nm}" user)')
    L += ["\t)", "\t(setup", "\t\t(pad_to_mask_clearance 0)", "\t\t(allow_soldermask_bridges_in_footprints no)",
          "\t\t(tenting front back)", "\t)", '\t(net 0 "")']
    for n in nets:
        L.append(f'\t(net {n} "{netname[n]}")')
    for ref, fp in enumerate(fps, 1):
        k = len(fp["pads"])
        c0 = fp["pads"][0]
        pitch = "1.27" if fp["pitch"] == 2 else "2.54"
        lib = f"synth:{'THT' if tht else 'SMD'}_1x{k}_P{pitch}mm"
        L += [f'\t(footprint "{lib}"', '\t\t(layer "F.Cu")', f'\t\t(uuid "{_uid(rng)}")',
              f"\t\t(at {_f(px(c0[0]))} {_f(py(c0[1]))})",
              f'\t\t(property "Reference" "U{ref}"', "\t\t\t(at 0 -1.5)", '\t\t\t(layer "F.SilkS")',
              f'\t\t\t(uuid "{_uid(rng)}")', "\t\t\t(effects", "\t\t\t\t(font", "\t\t\t\t\t(size 1 1)",
              "\t\t\t\t\t(thickness 0.15)", "\t\t\t\t)", "\t\t\t)", "\t\t)"]
        # KiCad adds these on load with random uuids; emit them seeded so load+save is byte-stable (pcb-rkq)
        for pname in ("Value", "Datasheet", "Description"):
            L += [f'\t\t(property "{pname}" ""', "\t\t\t(at 0 0)", '\t\t\t(layer "F.Fab")', "\t\t\t(hide yes)",
                  f'\t\t\t(uuid "{_uid(rng)}")', "\t\t\t(effects", "\t\t\t\t(font", "\t\t\t\t\t(size 1 1)",
                  "\t\t\t\t\t(thickness 0.15)", "\t\t\t\t)", "\t\t\t)", "\t\t)"]
        L += [f"\t\t(attr {'through_hole' if tht else 'smd'})"]
        for i, c in enumerate(fp["pads"]):
            n = pad_net.get(c)
            dx, dy = px(c[0]) - px(c0[0]), py(c[1]) - py(c0[1])
            if tht:
                L += [f'\t\t(pad "{i + 1}" thru_hole circle', f"\t\t\t(at {_f(dx)} {_f(dy)})", "\t\t\t(size 1.1 1.1)",
                      "\t\t\t(drill 0.6)", '\t\t\t(layers "*.Cu" "*.Mask")']
            else:
                L += [f'\t\t(pad "{i + 1}" smd circle', f"\t\t\t(at {_f(dx)} {_f(dy)})", "\t\t\t(size 1 1)",
                      '\t\t\t(layers "F.Cu" "F.Mask")']
            if n is not None:
                L.append(f'\t\t\t(net {n} "{netname[n]}")')
            L += [f'\t\t\t(uuid "{_uid(rng)}")', "\t\t)"]
        L.append("\t)")
    x0, y0, x1, y1 = px(0) - 1.0, py(0) - 1.0, px(nx - 1) + 1.0, py(ny - 1) + 1.0
    for a, b, c, d in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        L += ["\t(gr_line", f"\t\t(start {_f(a)} {_f(b)})", f"\t\t(end {_f(c)} {_f(d)})",
              "\t\t(stroke", "\t\t\t(width 0.05)", "\t\t\t(type solid)", "\t\t)", '\t\t(layer "Edge.Cuts")',
              f'\t\t(uuid "{_uid(rng)}")', "\t)"]
    lname = ["F.Cu", "B.Cu"]
    for n in nets:
        for (a, b, _ln) in planted[n]["segs"]:
            L += ["\t(segment", f"\t\t(start {_f(px(a[1]))} {_f(py(a[2]))})",
                  f"\t\t(end {_f(px(b[1]))} {_f(py(b[2]))})", f"\t\t(width {TRACK})",
                  f'\t\t(layer "{lname[a[0]]}")', f"\t\t(net {n})", f'\t\t(uuid "{_uid(rng)}")', "\t)"]
        for v in sorted(planted[n]["vias"]):
            L += ["\t(via", f"\t\t(at {_f(px(v[0]))} {_f(py(v[1]))})", f"\t\t(size {VIA_D})", f"\t\t(drill {VIA_DRILL})",
                  '\t\t(layers "F.Cu" "B.Cu")', f"\t\t(net {n})", f'\t\t(uuid "{_uid(rng)}")', "\t)"]
    L.append(")")
    return "\n".join(L) + "\n"


def pro_json() -> str:
    rules = {"min_clearance": 0.15, "min_track_width": 0.15, "min_via_diameter": 0.6,
             "min_through_hole_diameter": 0.3, "min_via_annular_width": 0.1, "min_hole_to_hole": 0.25,
             "min_hole_clearance": 0.25, "min_copper_edge_clearance": 0.3, "min_connection": 0.0,
             "allow_blind_buried_vias": False, "allow_microvias": False}
    cls = {"name": "Default", "clearance": 0.15, "track_width": 0.15, "via_diameter": 0.6, "via_drill": 0.3,
           "diff_pair_gap": 0.25, "diff_pair_width": 0.2, "microvia_diameter": 0.3, "microvia_drill": 0.1,
           "priority": 2147483647}
    d = dict(board=dict(design_settings=dict(rules=rules, track_widths=[0.0, 0.15],
                                             via_dimensions=[dict(diameter=0.0, drill=0.0), dict(diameter=0.6, drill=0.3)])),
             meta=dict(filename="reference.kicad_pro", version=3),
             net_settings=dict(classes=[cls], meta=dict(version=4), net_colors=None, netclass_assignments=None,
                               netclass_patterns=[]))
    return json.dumps(d, indent=2, sort_keys=True) + "\n"


# ---------------------------------------------------------------- driver
def generate(level: str, seed: int) -> tuple[str, dict]:
    """Return (reference pcb text, info). Deterministic in (level, seed)."""
    rng = random.Random(f"{FAMILY}:{level}:{seed}")
    prm = params(level, rng)
    layers, nnet, n_obst = prm["layers"], prm["nets"], prm["obstacles"]
    nets = list(range(1, nnet + 1))
    counts = {n: prm["pins"]() for n in nets}
    P = sum(counts.values())
    for attempt in range(150):
        nx, ny = prm["size"](), prm["size"]()
        try:
            fps = place(rng, P, nx, ny, prm["maxfp"], n_obst)
            split = len(fps) - n_obst
            real = [c for fp in fps[:split] for c in fp["pads"]]
            obst = [c for fp in fps[split:] for c in fp["pads"]]
            fpof = {c: j for j, fp in enumerate(fps) for c in fp["pads"]}
            for _ in range(50):
                rng.shuffle(real)
                assign, i = {}, 0
                for n in nets:
                    for c in real[i:i + counts[n]]:
                        assign[c] = n
                    i += counts[n]
                if all(len({fpof[c] for c, m in assign.items() if m == n}) > 1 for n in nets):
                    break
            else:
                raise Fail("assign")
            pad_net = dict(assign)
            for c in obst:
                pad_net[c] = None
            routed = route(rng, nx, ny, layers, pad_net, nets)
        except Fail:
            continue
        planted = {n: {"segs": segments(e, v, set(pad_net)), "vias": v} for n, (e, v) in routed.items()}
        length = sum(s[2] for n in nets for s in planted[n]["segs"]) * G
        nv = sum(len(planted[n]["vias"]) for n in nets)
        text = pcb_text(rng, layers, nx, ny, fps, pad_net, nets, planted)
        return text, {"planted_length_mm": round(length, 3), "planted_vias": nv, "copper_layers": layers,
                      "connections": sum(counts[n] - 1 for n in nets), "attempts": attempt + 1}
    raise Fail("no routable instance in 150 attempts")


def write_board(level: str, seed: int, out: Path) -> dict:
    from strip_board import strip_board
    text, info = generate(level, seed)
    d = Path(out) / f"synth-{level}-{seed}"
    d.mkdir(parents=True, exist_ok=True)
    ref, inp = d / "reference.kicad_pcb", d / "input.kicad_pcb"
    ref.write_text(text)
    for p in (ref, inp):
        p.with_suffix(".kicad_pro").write_text(pro_json())
    strip_board(ref, inp)
    return info


def finalize(level: str, seed: int, out: Path, info: dict) -> tuple[dict | None, str | None]:
    """Per-board checks (as scripts/build_boardset.py) and the manifest row."""
    from eval import integrity, metrics, sexpr
    from eval.suites import build
    d = Path(out) / f"synth-{level}-{seed}"
    ref, inp = d / "reference.kicad_pcb", d / "input.kicad_pcb"
    try:
        sexpr.parse_file(ref)
        st = build.stats(sexpr.parse_file(inp))
    except Exception as e:
        return None, f"unparseable: {str(e)[:80]}"
    integ = integrity.compare(inp, ref)
    if not integ["ok"]:
        return None, "integrity: " + json.dumps(integ["diffs"][:1])[:150]
    t = metrics.tiers(inp, ref)
    if not t["clean_pass"]:
        return None, (f"reference not clean_pass (T1={t['T1_shorts']} T2={t['T2_legal_completion']} "
                      f"T3={t['T3_drc_errors']} flags={t['flags']})")[:220]
    return {"id": d.name, "source_url": f"planted:seed={seed}", "license": "CC0 (generated)",
            "kicad_version": "9.0", "sha256_input": build.sha256(inp), "sha256_reference": build.sha256(ref),
            "copper_layers": st["copper_layers"], "routable_nets": st["nets"], "pads": st["pads"], "level": level,
            "family": FAMILY, "planted_length_mm": info["planted_length_mm"],
            "planted_vias": info["planted_vias"]}, None


def update_manifest(rows: list[dict], failed: list[dict]) -> None:
    mp = ROOT / "data" / "manifest.jsonl"
    old = [json.loads(l) for l in mp.read_text().splitlines() if l.strip()] if mp.exists() else []
    new_ids = {r["id"] for r in rows} | {f["id"] for f in failed}
    keep = [r for r in old if r["id"] not in new_ids]
    mp.write_text("".join(json.dumps(r) + "\n" for r in keep + rows))
    ids = sorted((r["id"] for r in keep + rows if r.get("family") == FAMILY),
                 key=lambda s: (s.split("-")[1], int(s.split("-")[2])))
    (ROOT / "data" / "manifests").mkdir(exist_ok=True)
    (ROOT / "data" / "manifests" / "synth-v0.json").write_text(json.dumps(
        dict(name="synth-v0", family=FAMILY, n=len(ids), ids=ids, failed=failed,
             note="planted-solution boards, scripts/synth/planted.py; L0/L1 declare 2 copper layers but plant on F.Cu only (KiCad 9 rejects F.Cu-only boards)"),
        indent=1) + "\n")


def main(argv=None) -> dict:
    ap = argparse.ArgumentParser()
    ap.add_argument("--level", default="all")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=str(ROOT / "data" / "boards"))
    ap.add_argument("--no-manifest", action="store_true")
    a = ap.parse_args(argv)
    levels = ["L0", "L1", "L2"] if a.level == "all" else [a.level]
    rows, failed = [], []
    for lv in levels:
        for s in range(a.seed, a.seed + a.n):
            try:
                info = write_board(lv, s, a.out)
            except Fail as e:
                failed.append({"id": f"synth-{lv}-{s}", "reason": str(e)})
                continue
            if a.no_manifest:
                rows.append({"id": f"synth-{lv}-{s}"})
                continue
            row, why = finalize(lv, s, a.out, info)
            if row:
                rows.append(row)
            else:
                failed.append({"id": f"synth-{lv}-{s}", "reason": why})
    if not a.no_manifest:
        if levels == ["L3"]:   # own manifest; data/manifest.jsonl and synth-v0.json stay untouched
            (ROOT / "data" / "manifests" / "synth-v1-L3.json").write_text(json.dumps(
                dict(name="synth-v1-L3", family=FAMILY, n=len(rows), ids=[r["id"] for r in rows], rows=rows,
                     failed=failed, note="planted dense 2-layer level L3 (pcb-7nx), dev-v2 candidates"),
                indent=1) + "\n")
        else:
            update_manifest(rows, failed)
    return {"ok": len(rows), "failed": len(failed), "failures": failed[:5]}


if __name__ == "__main__":
    print(json.dumps(main()))
