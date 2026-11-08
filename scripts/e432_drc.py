"""E432: DRC counts by type for boards. usage: e432_drc.py <board.kicad_pcb>..."""
import collections, json, os, subprocess, sys
for b in sys.argv[1:]:
    o = os.path.join(os.environ.get("TMPDIR", "/tmp"), "e432drc.json")
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "-o", o, b], capture_output=True)
    d = json.load(open(o))
    print(b.split("/")[2][-2:]+b.split("/")[1][-6:] if "eval" in b else b.split("/")[-2], dict(collections.Counter(v["type"] for v in d["violations"])))
