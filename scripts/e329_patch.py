import re,pathlib
p=pathlib.Path("router/fr_keepout/trunk_fix.py"); s=p.read_text()
s=s.replace('''    out, miss = [], 0
    for e in kept["segments"]:''','''    out, miss = [], 0
    import os
    ty = os.environ.get("E329_TRUNK_TYPE", "fix")  # E329: fix (default) | normal (arm U, no type) | shove_fix (arm S)
    tys = "" if ty == "normal" else "(type %s)" % ty
    for e in kept["segments"]:''')
s=s.replace('(net %s)(type fix))" % (','(net %s)%s)" % (')
s=s.replace('um(e["b"][0]), um(-e["b"][1]), tok))','um(e["b"][0]), um(-e["b"][1]), tok, tys))')
p.write_text(s)
q=pathlib.Path("router/fr_keepout/__main__.py"); t=q.read_text()
t=t.replace('''        if os.environ.get("E322_TRUNKS"):
            _r = subprocess''','''        if os.environ.get("E322_TRUNKS") and os.environ.get("E329_TRUNK_TYPE", "fix") == "fix":  # movable trunks (E329) are already in FR's result
            _r = subprocess''')
q.write_text(t)
