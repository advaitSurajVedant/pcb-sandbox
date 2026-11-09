"""E482 s1: SHORT and ANGLE stage-1 net groups per board -> runs/builder/e482/groups/<board>.json (+ <board>_<G>_nets.txt).
SHORT = signal nets whose longest pad-MST edge is in the shortest third. ANGLE = signal nets whose length-weighted
dominant pad-MST angle (E479's 4-way binning) is the most common group. Power nets excluded."""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)

FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARDS = {"PSLab": "kitspace_PSLab", "Aleste": "Aleste-520EX_aleste", "120ch": "kitspace_120-channel-test-board",
          "ExG": "OpenHardwareExG_Shield_OpenHardwareExG_Shield", "nunchuk": "nunchuk_rf_hw_NunchukRF_V3"}
OUT = ROOT / "runs/builder/e482/groups"


def grp(dx, dy):
    a = math.degrees(math.atan2(dy, dx)) % 180.0
    return int(((a + 22.5) % 180.0) // 45)


def mst(pts):
    n = len(pts)
    P = np.array(pts)
    best = np.full(n, np.inf)
    frm = np.full(n, -1)
    used = np.zeros(n, bool)
    best[0] = 0
    edges = []
    for _ in range(n):
        u = int(np.argmin(np.where(used, np.inf, best)))
        used[u] = True
        if frm[u] >= 0:
            edges.append((int(frm[u]), u))
        d = np.hypot(P[:, 0] - P[u, 0], P[:, 1] - P[u, 1])
        m = (~used) & (d < best)
        best[m] = d[m]
        frm[m] = u
    return edges


def find_dir(key):
    c = [d for d in FR.iterdir() if d.name == "pcbench__" + key]
    return c[0]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    summ = {}
    for short, key in BOARDS.items():
        d = find_dir(key)
        b = A.parse_board(d / "input.kicad_pcb")
        by = {}
        for p in b["pads"]:
            if p[7]:
                by.setdefault(b["nets"][p[7]], []).append((p[0], p[1]))
        info = {}
        for n, pts in by.items():
            if A._is_power(n):
                continue
            pts = list(dict.fromkeys(pts))
            if len(pts) < 2:
                continue
            es = [(pts[i], pts[j]) for i, j in mst(pts)]
            lens = [math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in es]
            h = [0.0] * 4
            for (p, q), L in zip(es, lens):
                h[grp(q[0] - p[0], q[1] - p[1])] += L
            info[n] = {"maxlen": max(lens), "conns": len(es), "ang": max(range(4), key=lambda i: h[i])}
        order = sorted(info, key=lambda n: info[n]["maxlen"])
        short_set = order[: max(1, len(order) // 3)]
        cnt = [sum(1 for n in info if info[n]["ang"] == g) for g in range(4)]
        ga = max(range(4), key=lambda g: cnt[g])
        ang_set = [n for n in info if info[n]["ang"] == ga]
        res = {"dir": d.name, "signal_nets": len(info), "signal_conns": sum(v["conns"] for v in info.values()),
               "angle_group_counts": cnt, "angle_group": ga}
        for tag, s in (("SHORT", short_set), ("ANGLE", ang_set)):
            res[tag] = {"nets": len(s), "conns": sum(info[n]["conns"] for n in s), "names": sorted(s)}
            (OUT / f"{short}_{tag}_nets.txt").write_text("\n".join(sorted(s)) + "\n")
        (OUT / f"{short}.json").write_text(json.dumps(res, indent=1))
        summ[short] = {k: (v if not isinstance(v, dict) else {a: v[a] for a in ("nets", "conns")}) for k, v in res.items()
                       if k != "dir"}
    print(json.dumps(summ))


main()
