"""Runs scripts/e481_s2.py with its logic untouched; only the plan path and the output paths are swapped (so E481's files stay)."""
import pathlib
R = pathlib.Path(__file__).resolve().parent.parent
src = (R / 'scripts/e481_s2.py').read_text()
src = src.replace('data/trunks-e478/', 'data/trunks-e483/').replace('runs/builder/e481/s2', 'runs/builder/e483/s1_e481')
src = src.replace('Path(__file__).resolve().parent.parent', 'Path(%r)' % str(R))
exec(compile(src, 'e481_s2(e483)', 'exec'))
