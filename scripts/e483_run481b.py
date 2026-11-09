import pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
tag = sys.argv[2] if len(sys.argv) > 2 else 'b0'
src = (R / 'scripts/e481_s2.py').read_text()
src = src.replace('data/trunks-e478/', sys.argv[1] + '/').replace('runs/builder/e481/s2', 'runs/builder/e483/s1b_' + tag)
src = src.replace('Path(__file__).resolve().parent.parent', 'Path(%r)' % str(R))
exec(compile(src, 'e481_s2(e483b)', 'exec'))
