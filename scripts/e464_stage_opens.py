"""Open connections after each stage snapshot of one board dir (informational). Usage: e464_stage_opens.py <boarddir>"""
import importlib.util, sys, glob, os
spec = importlib.util.spec_from_file_location("autopsy", "/home/advait/pcb-sandbox/tools/autopsy.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
d = sys.argv[1]
inp = os.path.join(d, "input.kicad_pcb")
for f in sorted(glob.glob(os.path.join(d, "stages", "*.kicad_pcb"))):
    try:
        r = m.autopsy(f, inp)
        print(os.path.basename(f), r.get("connections"), {k: v for k, v in r.items() if isinstance(v, (int, float))})
    except Exception as e:
        print(os.path.basename(f), "err", str(e)[:80])
