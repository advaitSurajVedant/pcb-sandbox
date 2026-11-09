"""E485: run the unchanged E481 checker on data/trunks-e485 (copy of e483_run481b with another dir). usage: python3 scripts/e485_run.py [tag]"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
tag = sys.argv[1] if len(sys.argv) > 1 else 'c'
src = (R / 'scripts/e481_s2.py').read_text()
src = src.replace('data/trunks-e478/', 'data/trunks-e485/').replace('runs/builder/e481/s2', 'runs/builder/e485/chk_' + tag)
src = src.replace('Path(__file__).resolve().parent.parent', 'Path(%r)' % str(R))
exec(compile(src, 'e481_s2(e485)', 'exec'))
