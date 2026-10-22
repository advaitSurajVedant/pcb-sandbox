"""pcb-ksyd (grouping-model-v1): bundle order for the grid fallback (opt-in `--bundle-order`).

compute(board): run under KiCad's python (pcbnew + numpy): one connection per MST edge of every net's pads
(router.learn.label_pairs.mst, nets of 2..80 pads), bundles from router.learn.predict_groups (model_v2.npz). The
board is the INPUT board only; nothing is read from pred/ files.
order_open(todo, data): reorder the open connections [(net, uuidA, uuidB, (x1, y1), (x2, y2))]: bundled ones first,
widest bundle first (program.md rule 1c), lanes inside a bundle in lane order, then the unbundled in their old order.
Deterministic. CLI: python3 bundles.py <board> <out.json | ->.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MATCH_MM = 5.0
GROUP_SOURCE = None  # pcb-ldt0: "same_part" = opt-in groups by shared part (--group-source); None = model groups


def compute(board: str, group_source: str | None = None) -> dict:
    sys.path.insert(0, str(ROOT))
    import pcbnew
    from router.learn.label_pairs import NM, mst
    from router.learn.predict_groups import predict_groups
    b = pcbnew.LoadBoard(str(board))
    nets: dict = {}
    parts: dict = {}
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            n = pad.GetNetname()
            if n:
                parts.setdefault(n, set()).add(fp.GetReference())
                nets.setdefault(n, []).append((round(pad.GetPosition().x / NM, 4), round(pad.GetPosition().y / NM, 4)))
    conns = []
    for n, pl in sorted(nets.items()):
        if 2 <= len(pl) <= 80:
            for k, (u, v) in enumerate(mst(pl)):
                conns.append({"id": f"{n}#{k}", "net": n, "a": pl[u], "b": pl[v]})
    gs = predict_groups(conns, 0.4, net_parts=parts if group_source == "same_part" else None)
    return {"conns": conns, "bundles": [{"conns": g["conns"], "nets": g["nets"]} for g in gs]}


def compute_sub(board, timeout: float = 60.0) -> dict | None:
    """compute() in /usr/bin/python3; None on any failure (the caller keeps the old order)."""
    try:
        p = subprocess.run(["/usr/bin/python3", str(Path(__file__).resolve()), str(board), "-"]
                           + ([GROUP_SOURCE] if GROUP_SOURCE else []),
                           capture_output=True, text=True, timeout=timeout, cwd=str(ROOT))
        return json.loads([ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1])
    except Exception:  # noqa: BLE001 - optional
        return None


def _d(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def bundle_of(open_conns: list, data: dict) -> list:
    """For each open connection (net, ua, ub, p1, p2): (bundle index, lane) or None."""
    cid = {}
    for bi, g in enumerate(data["bundles"]):
        for lane, c in enumerate(g["conns"]):
            cid[c] = (bi, lane)
    by_net: dict = {}
    for c in data["conns"]:
        by_net.setdefault(c["net"], []).append(c)
    out = []
    for net, _ua, _ub, p1, p2 in open_conns:
        best, bc = MATCH_MM, None
        for c in by_net.get(net, ()):
            cost = min(_d(c["a"], p1) + _d(c["b"], p2), _d(c["a"], p2) + _d(c["b"], p1))
            if cost < best:
                best, bc = cost, c
        out.append(cid.get(bc["id"]) if bc else None)
    return out


def order_open(todo: list, data: dict) -> tuple[list, int]:
    """(reordered todo, number of open connections inside a bundle)."""
    if not data or not data.get("bundles"):
        return list(todo), 0
    size = [len(g["conns"]) for g in data["bundles"]]
    where = bundle_of(todo, data)
    keyed = []
    for i, (t, w) in enumerate(zip(todo, where)):
        keyed.append(((0, -size[w[0]], w[0], w[1], i) if w else (1, 0, 0, 0, i), t))
    keyed.sort(key=lambda kt: kt[0])
    return [t for _, t in keyed], sum(1 for w in where if w)


if __name__ == "__main__":
    res = compute(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None)
    if sys.argv[2] == "-":
        print(json.dumps(res))
    else:
        Path(sys.argv[2]).write_text(json.dumps(res))
