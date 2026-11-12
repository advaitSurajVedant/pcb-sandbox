"""v69 DSN pre-check (offline, no Freerouting): v69 = v63 env + PCB_E513=1. For each stored E513 board, apply the
v69 rule step (rules.e508_scoped, margin 0) to the stored plain DSN and compare with the stored rings DSN; for other
dev boards check the ring check does not fire (DSN unchanged = v63's). Writes runs/builder/e513/V69.md."""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import sexpr
from router.fr_keepout import rules
W = ROOT / "runs/builder/e513/work"
rows = []
for d in sorted(W.glob("s0-plain-*")):
    name = d.name[len("s0-plain-"):]
    r = W / ("s0-rings-" + name)
    if not r.exists():
        continue
    pdsn = (d / "fr-work/board.dsn").read_text(errors="replace")
    rdsn = (r / "fr-work/board.dsn").read_text(errors="replace")
    new, info = rules.e508_scoped(pdsn, sexpr.parse_file(d / "input.kicad_pcb"), margin_mm=0.0)
    rows.append((name.split("_")[0], info.get("fired"), info.get("pads_with_local_clearance"), new.split("\n",1)[1] == rdsn.split("\n",1)[1], pdsn.split("\n",1)[1] == rdsn.split("\n",1)[1]))
DUMMY = (W / "s0-plain-mppt-2420-hc_mppt-2420-hc/fr-work/board.dsn").read_text(errors="replace")
others = []
for b in ["carte_test", "ecc83-pp", "complex_hierarchy", "custom_pads_test", "ecc83-pp_v2"]:
    p = ROOT / "data/boards" / b / "input.kicad_pcb"
    if not p.exists():
        continue
    try:
        _, info = rules.e508_scoped(DUMMY, sexpr.parse_file(p), margin_mm=0.0)
        others.append((b, info.get("fired"), info.get("pads_with_local_clearance")))
    except Exception as e:
        others.append((b, "err", str(e)[:40]))
L = ["# v69 DSN pre-check (offline; informational)", "", "v69 = v63 + PCB_E513=1 (rules.e508_scoped, margin 0.0). Stored-DSN test: e508_scoped(plain DSN) == rings DSN?", "",
     "| board | ring check fired | pads with own rule | v69 DSN == stored rings DSN | rings DSN == plain DSN |", "|---|---|---|---|---|"]
L += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in rows]
L += ["", "Other dev boards (ring check on the board itself; fired=False means v69 DSN == v63 DSN):", "", "| board | fired | pads |", "|---|---|---|"]
L += [f"| {a} | {b} | {c} |" for a, b, c in others]
(ROOT / "runs/builder/e513/V69.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
