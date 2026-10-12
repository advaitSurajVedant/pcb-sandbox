"""pcb-no12: write router/candidates/fr-keepout.json version 23 = v22's command + --grid-rules (note prepended)."""
import json
from pathlib import Path
p = Path(__file__).resolve().parents[1] / "router/candidates/fr-keepout.json"
d = json.loads(p.read_text())
assert d["version"] == 22 and "--grid-rules" not in d["command"]
d["command"] = d["command"] + ["--grid-rules"]
d["version"] = 23
d["note"] = ("v23 (pcb-no12; fix on the frozen line, the pin stays v21): `--grid-rules` (command switch, default off): the fallback's grid "
             "also sees board-edge arcs as fine chords (ARC), drilled holes as obstacles (HOLE: hole wall to other-net copper, hole to hole; "
             "its via-drill-to-track term is skipped on routed layers where c + via_d/2 already holds it: that term cost +5 s of deadline per "
             "grid call on pwm-2420-lus and lost 2 connections to time, not to DRC) and pad mask openings (MASK). Informational replays on 51 "
             "boards (28 dev-v2 + 23 place-v2): 0 worse, 10 better (mearm 6 -> 0 open, rgb-strip 11 -> 0). v22 and older command lines are "
             "unchanged without the switch. " + d["note"])
p.write_text(json.dumps(d, indent=1) + "\n")
