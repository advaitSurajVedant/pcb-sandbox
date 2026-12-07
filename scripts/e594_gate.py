"""E594 offline gate: bobc candidates_any contains E591's blind C008 poses. Writes runs/e594/gate.md."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e589_launch as L  # noqa: E402
from router.place import bigfirst_any as G  # noqa: E402
from router.place import pcb_ops  # noqa: E402

S = L.V10 / "bobc_matrix_clock" / "place"
d = pcb_ops.dump(str(S / "input.kicad_pcb"), str(S / "fixed.json"))
ref = L.poses((ROOT / "runs/e591/arms/bobc_matrix_clock/C008-state0/input.kicad_pcb").read_text())
cands = G.candidates_any(d)
ch = G.chain(d)
best = None
for i, c in enumerate(cands):
    err, turn_ok = 0.0, True
    for r, (x, y, rot) in c["poses"].items():
        rx, ry, rr = ref[r][:3]
        err = max(err, abs(x - rx), abs(y - ry))
        turn_ok &= abs((rot - rr + 180) % 360 - 180) < 1e-6
    key = (not turn_ok, err)
    if best is None or key < best[0]:
        best = (key, i, c, err, turn_ok)
ok = best[3] <= 0.5 and best[4] and set(best[2]["poses"]) == {r for r in ref if r in best[2]["poses"]}
out = ["# E594 gate: bobc contains C008 poses", "", "Result: **%s**" % ("PASS" if ok else "FAIL"),
       "- candidates: %d, big parts: %d, units: %d" % (len(cands), len(ch["big"]), len(ch["units"])),
       "- unit order: " + " ".join("%s(%s)" % (u["hub"], ",".join(u["sats"])) for u in ch["units"]),
       "- nearest candidate #%d params %s" % (best[1], best[2]["params"]),
       "- largest pose error %.3f mm, turns same: %s" % (best[3], best[4])]
(ROOT / "runs/e594").mkdir(parents=True, exist_ok=True)
(ROOT / "runs/e594/gate.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
