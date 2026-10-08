"""Informational (pcb-oke): import FR's SES into the board, DRC under the evaluator policy, list conflict violations.
usage: xy_prelegal.py <fr-work dir> ; writes <fr-work>/prelegal.kicad_pcb"""
import sys
from pathlib import Path

from eval import drc, kicad_py, metrics
from router.fr_keepout import keepout

w = Path(sys.argv[1])
ses = w / "board.ses"
txt, _ = keepout.clamp_ses(ses.read_text(), 0.0)
out = w / "prelegal.kicad_pcb"
kicad_py.run("import-ses", w / "board.kicad_pcb", ses, out)
r = drc.run(out, rules_from=w / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
print({"errors": r["errors"], "shorts": r["shorts"]})
for v in r["report"].get("violations", []):
    if v["severity"] == "error":
        print(v["type"], v["description"][:70], [(i["description"][:45], i.get("uuid", "")[:8]) for i in v["items"]][:3])
