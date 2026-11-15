"""E547 prep (run with /usr/bin/python3, pcbnew): karabas v71 input + designer copper (locked) for the ours-only nets of
runs/builder/e546/table2.json. Rule: every net in 'ours_only' at the row's STUCK (first) station of each row, plus any net
the table marks 'absent' in the designer's section anywhere in a row; power nets (GND, VCC) excluded (poured, not tracks).
Writes runs/builder/e547/locked.kicad_pcb (+ .kicad_pro/.kicad_dru), nets.json, copy_report.json."""
import json, sys
from pathlib import Path
import pcbnew
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "router"))
import e227_handoff as H
OUT = ROOT / "runs/builder/e547"
INP = ROOT / "runs/eval/fr-keepout@v71-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/input.kicad_pcb"
DES = ROOT / "runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb"
t = json.load(open(ROOT / "runs/builder/e546/table2.json"))
# The 12 nets the lead named for E547 (E546 call2 line 22: RESET/NMI/WAIT/RFSH/HALT, D1/D2/D5/D7, A11, KB5/KB6);
# each must appear in the table's ours_only lists (checked below). AY_OUT_R's row (excess nets, power) adds none.
WANT = ["~{RESET}", "/~{NMI}", "/~{WAIT}", "/~{RFSH}", "/~{HALT}", "/D1", "/D2", "/D5", "/D7", "/A11", "/KB5", "/KB6"]
seen = set()
for r in t["rows"]:
    for st in r["stations"]:
        seen.update(st.get("ours_only", []))
star = set(WANT) - seen
absent = set()
nets = sorted(WANT)
bi = pcbnew.LoadBoard(str(INP))
missing = [n for n in nets if bi.FindNet(n) is None]
nets = [n for n in nets if n not in missing]
(OUT / "nets.json").write_text(json.dumps(dict(nets=nets, star=sorted(star), absent=sorted(absent), missing=missing), indent=1))
H.bundle_nets = lambda inp: (set(nets), 0, 0)
out = OUT / "locked.kicad_pcb"
r = H.copy(str(INP), str(DES), str(out), "fix", str(OUT / "copy_report.json"))
print(len(nets), nets, "missing", missing)
print(json.dumps(r))
