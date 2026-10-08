"""pcb-r9e: add reference copper to the input one net at a time; refill (eval/kicad_py) + DRC; count starved_thermal."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import drc, kicad_py, sexpr  # noqa: E402

D = Path("data/boards/opulo-inc__lumenpnp__pi-interface__548176")
inp, ref = sexpr.parse_file(D / "input.kicad_pcb"), sexpr.parse_file(D / "reference.kicad_pcb")
nets = {sexpr.atom(n, 1): sexpr.atom(n, 2) for n in sexpr.children(ref, "net")}
cu = [c for c in ref[1:] if isinstance(c, list) and sexpr.head(c) in ("segment", "via")]


def net_of(c):
    return sexpr.atom(sexpr.find(c, "net"))


tmp = Path(os.environ.get("TMPDIR", "/tmp")) / "r9e"
tmp.mkdir(exist_ok=True)
for n in ("x", "y"):
    (tmp / (n + ".kicad_pro")).write_bytes((D / "input.kicad_pro").read_bytes())


def trial(name, items):
    p, q = tmp / "x.kicad_pcb", tmp / "y.kicad_pcb"
    p.write_text(sexpr.dump(list(inp) + items) + "\n")
    kicad_py.run("refill", p, q)
    s = drc.run(q)
    return {"variant": name, "n_items": len(items), "starved": s["by_type"].get("starved_thermal"),
            "errors": s["errors"], "unconnected": s["unconnected"]}


out = [trial("input", [])]
for n in sorted({net_of(c) for c in cu}, key=str):
    out.append(trial("net " + str(nets.get(n, n)), [c for c in cu if net_of(c) == n]))
out.append(trial("all", cu))
Path("runs/builder/r9e_diag.json").write_text(json.dumps(out, indent=1))
for r in out:
    print(json.dumps(r))
