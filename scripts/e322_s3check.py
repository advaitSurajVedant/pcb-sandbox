"""E322 s3 checks 3-4 (run with /usr/bin/python3): DSN from the bare board + fixed trunk wires; counts; net/pad counts."""
import json, re, sys
sys.path.insert(0, "/home/advait/pcb-sandbox")
import pcbnew
from pathlib import Path
from router.fr_keepout import trunk_fix
from eval import kicad_py
O = Path("runs/builder/e322_s3")
bare = Path("runs/builder/e318/L/input.kicad_pcb")
kept = json.load(open(O / "kept.json"))
kicad_py.run("export-dsn", bare, O / "bare.dsn")
text = (O / "bare.dsn").read_text()
text2, info = trunk_fix.apply(text, kept)
(O / "route.dsn").write_text(text2)
fix = re.findall(r"\(wire \(path (\S+) (\d+)\s+(-?\d+) (-?\d+)\s+(-?\d+) (-?\d+)\)\(net (\S+)\)\(type fix\)\)", text2)
b0, b1 = pcbnew.LoadBoard(str(bare)), pcbnew.LoadBoard(str(O / "kept.kicad_pcb"))
res = dict(kept_segments=len(kept["segments"]), dsn_fixed_wires=len(fix), apply_info=info,
           nets=(len(b0.GetNetsByNetcode()), len(b1.GetNetsByNetcode())), pads=(len(b0.GetPads()), len(b1.GetPads())),
           tracks_kept_board=len([t for t in b1.GetTracks()]), tracks_bare=len([t for t in b0.GetTracks()]),
           dsn_nets=len(re.findall(r"\n\s+\(net ", text)), dsn_nets2=len(re.findall(r"\n\s+\(net ", text2)))
json.dump(res, open(O / "check34.json", "w"))
print(json.dumps(res))
