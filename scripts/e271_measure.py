"""E271 s1 measure: ALONE (E270) vs ALONE+stubs on 3 boards. Informational. Run with uv run python."""
import json, math, shutil, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import e266_split as S
import e268_parts as P
ROOT, ap = S.ROOT, S.ap
E0 = ROOT / "runs/builder/e270"
E1 = ROOT / "runs/builder/e271"
names = [p.name for p in E0.iterdir() if (p / "s0/routed_stub.kicad_pcb").exists()]


def stub_left(n):
    s0 = E0 / n / "s0"
    a = ap.parse_board(s0 / "alone_in.kicad_pcb")
    b = ap.parse_board(s0 / "alone_stub_in.kicad_pcb")
    r = ap.parse_board(s0 / "routed_stub.kicad_pcb")
    stubs = b["tracks"][len(a["tracks"]):] if len(b["tracks"]) > len(a["tracks"]) else b["tracks"]
    tot = left = 0.0
    for t in stubs:
        L = math.hypot(t[2] - t[0], t[3] - t[1])
        tot += L
        for q in r["tracks"]:
            if q[5] != t[5] or q[6] != t[6]:
                continue
            if ap._pt_seg(t[0], t[1], (q[0], q[1], q[2], q[3])) < 0.03 and ap._pt_seg(t[2], t[3], (q[0], q[1], q[2], q[3])) < 0.03:
                left += L
                break
    return tot, left


res = {}
T = defaultdict(float)
for n in sorted(names):
    d = E1 / "stub" / n / "s0"
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy(E0 / n / "s0/input.kicad_pcb", d / "input.kicad_pcb")
    shutil.copy(E0 / n / "s0/routed_stub.kicad_pcb", d / "routed.kicad_pcb")
    S.RUN = P.RUN = E0
    a = S.run(n)
    ca = P.run(n)
    S.RUN = P.RUN = E1 / "stub"
    s = S.run(n)
    cs = P.run(n)
    inp = ap.parse_board(E0 / n / "s0/input.kicad_pcb")
    bundles = ap.find_bundles(inp, str(E0 / n / "s0/input.kicad_pcb"), ap.ratsnest(inp, max_pads=5000))
    bn = {x for b in bundles for x in b["nets"]}
    op = {}
    for k, f in (("alone", "routed"), ("stub", "routed_stub")):
        b = ap.parse_board(E0 / n / f"s0/{f}.kicad_pcb")
        op[k] = len({b["nets"][o[4]] for o in ap.ratsnest(b, max_pads=5000)} & bn)
    tot, left = stub_left(n)
    res[n] = dict(kept_alone=a["kept"], kept_stub=s["kept"], fan_alone=ca["cls"].get("FANOUT", 0), fan_stub=cs["cls"].get("FANOUT", 0),
                  div_alone=ca["div"], div_stub=cs["div"], open_alone=op["alone"], open_stub=op["stub"], stub_mm=tot, stub_left=left,
                  cls_stub=cs["cls"])
    for k in ("kept_alone", "kept_stub", "fan_alone", "fan_stub", "div_alone", "div_stub", "open_alone", "open_stub", "stub_mm", "stub_left"):
        T[k] += res[n][k]
L = ["# E271 s1 (informational): ALONE vs ALONE+stubs, 3 boards"]
for n, r in res.items():
    L.append(f"- {n}: kept {r['kept_alone']:.0f}->{r['kept_stub']:.0f}, FANOUT {r['fan_alone']:.0f}->{r['fan_stub']:.0f}, diverged {r['div_alone']:.0f}->{r['div_stub']:.0f}, open nets {r['open_alone']}->{r['open_stub']}, stub mm {r['stub_mm']:.0f} still in copper {r['stub_left']:.0f}, classes {({k: round(v) for k, v in r['cls_stub'].items()})}")
L.append("TOTAL " + ", ".join(f"{k} {v:.0f}" for k, v in T.items()))
L.append("Stop line: FANOUT_stub <= 1538 AND kept_stub >= 1991 AND open_stub <= open_alone (denominator designer 2844)")
(E1 / "s1_b.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
