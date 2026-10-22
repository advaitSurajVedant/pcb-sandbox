"""pcb-7rus part 2: scorer tier fields, ON (part2 folder) vs OFF (stored v34 e10 r1), two boards (informational)."""
import sys
from pathlib import Path

sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

S = Path("runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2")
for b in ["RASPMINI_RASPmini", "kitspace_PIS"]:
    for arm, d in (("ON", Path("runs/builder/pcb-7rus/part2") / b), ("OFF", S / f"pcbench__{b}" / "s0")):
        t = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", 300)
        print(b, arm, {k: t.get(k) for k in ("T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors",
                                              "T3_all", "T5_vias", "clean_pass", "flags")})
