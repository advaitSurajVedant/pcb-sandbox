"""Print the error-level DRC violations new in the straightened board (vs the original) for boards named in argv."""
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")
from eval import drc, metrics  # noqa: E402

R = Path("runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2")
V = Path("runs/builder/tidy-small-v2")
for pat in sys.argv[1:]:
    for d in sorted(R.glob(f"*{pat}*")):
        s0, o = d / "s0", V / d.name
        if not (o / "straight.kicad_pcb").is_file():
            continue
        cnt = []
        for f in (s0 / "routed.kicad_pcb", o / "straight.kicad_pcb"):
            r = drc.run(f, rules_from=s0 / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
            cnt.append(Counter((v["type"], v["items"][0]["description"][:40] if v["items"] else "", v["items"][-1]["description"][:40] if v["items"] else "")
                               for v in r["report"]["violations"] if v.get("severity") == "error" and not drc._is_excluded(v)))
            cnt[-1].update(("unconnected",) for _ in r["report"].get("unconnected_items") or [])
        print(d.name[:40], "NEW:", dict((k, n - cnt[0].get(k, 0)) for k, n in cnt[1].items() if n > cnt[0].get(k, 0)))
