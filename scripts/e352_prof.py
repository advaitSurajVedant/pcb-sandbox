"""profile one lay: uv run python scripts/e352_prof.py <board> [arm]  -> top lines in runs/builder/e352/prof_<board>.txt"""
import sys, os, pstats, io, subprocess
sys.path.insert(0, '/home/advait/pcb-sandbox')
os.chdir('/home/advait/pcb-sandbox')
b = sys.argv[1]; arm = sys.argv[2] if len(sys.argv) > 2 else 'SR'
sys.argv = ['x']
from router import e346_run  # noqa: F401  (registers the arms)
from router import e338_lay_search as m
a = m.e5.ap()
des = a._designer(m.ROOT, "pcbench__" + b) or a._designer(m.ROOT, b)
env = dict(os.environ, E318_SHORT="1", E337_DES=str(des), **m.ARMS[arm])
wd = m.ROOT / 'runs/builder/e346/lay/work' / b / arm
out = 'runs/builder/e352/prof_%s.prof' % b
subprocess.run(['/usr/bin/python3', '-m', 'cProfile', '-o', out, '-m', 'router.fr_keepout.lane_ribbon_lay', str(wd / 'input.kicad_pcb'),
                '/tmp/claude/prof_out.kicad_pcb'], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
s = io.StringIO()
pstats.Stats(out, stream=s).sort_stats('cumulative').print_stats(16)
open('runs/builder/e352/prof_%s.txt' % b, 'w').write(s.getvalue())
print('\n'.join(l[:140] for l in s.getvalue().splitlines()[6:26]))
