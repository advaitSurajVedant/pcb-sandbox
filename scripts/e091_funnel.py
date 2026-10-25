"""E091: the E089 funnel (scripts/e089_funnel.py, unchanged logic) with output in runs/builder/e091 and the core's
legality stats added. Run with PCB_E091=1 for the fan-out fix. /usr/bin/python3 scripts/e091_funnel.py <board>"""
import sys
from pathlib import Path

src = (Path(__file__).with_name("e089_funnel.py")).read_text()
src = src.replace("runs/builder/e089", "runs/builder/e091")
src = src.replace('keys = ("dropped_stub",', 'keys = ("overlaps", "stub_fail_head", "stub_fail_tail", "core_total", "ribbons_found", "dropped_stub",')
src = src.replace('if __name__ == "__main__":', 'if False:')
src = src.replace("ROOT = Path(__file__).resolve().parents[1]", "ROOT = Path(%r)" % str(Path(__file__).resolve().parents[1]))
g = {"__name__": "e091_inner", "__file__": __file__}
exec(compile(src, "e091_inner", "exec"), g)
if __name__ == "__main__":
    g["run"](sys.argv[1])
