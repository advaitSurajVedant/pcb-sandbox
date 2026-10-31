"""E279 s3: per stage of a run, segment/via count and partial score. usage: e279_stage_cnt.py <run dir>"""
import importlib.util, json, sys
from pathlib import Path
R = Path(sys.argv[1])
sp = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
for f in sorted((R / "stages").glob("*.kicad_pcb")) + [R / "routed.kicad_pcb"]:
    t = f.read_text()
    try:
        a = m.autopsy(str(f), str(R / "alone_in.kicad_pcb"))
        sc = (a.get("done"), a.get("live"), a.get("dead"), a.get("connections"))
    except Exception as e:
        sc = repr(e)[:60]
    print(f.name, t.count("(segment"), t.count("(via"), sc, flush=True)
