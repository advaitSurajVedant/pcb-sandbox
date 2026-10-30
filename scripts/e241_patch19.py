p="router/core/spine.py"
s=open(p).read()
old="                    if q is not None:\n                        L_ = (0 if"
new="                    if os.environ.get('E241_DBG'):\n                        print('  spine', gk, pa_dir, pb_dir, 'ok' if q is not None else w_, [round(x, 1) for x in sa + sb], flush=True)\n"+old
assert s.count(old)==1
open(p,"w").write(s.replace(old,new))
