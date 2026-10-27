import re
p='router/fr_keepout/e161.py'; s=open(p).read()
s=s.replace('''    for ext in (".kicad_pro", ".kicad_dru"):
        if rb.with_suffix(ext).is_file():
            shutil.copyfile(rb.with_suffix(ext), (d / inp.name).with_suffix(ext))
''','''    for ext in (".kicad_pro", ".kicad_dru"):
        if rb.with_suffix(ext).is_file():
            shutil.copyfile(rb.with_suffix(ext), (d / inp.name).with_suffix(ext))
    for x in rb.parent.glob("input.*"):   # E181: the scorer also needs the rule set record and the designer list (input.designer.json)
        if x.suffix != ".kicad_pcb" and not (d / x.name).exists():
            shutil.copyfile(x, d / x.name)
''')
open(p,'w').write(s)
p='router/fr_keepout/__main__.py'; s=open(p).read()
s=s.replace('''    plan_info = None
    e155 = os.environ.get("PCB_E155")''','''    if os.environ.get("PCB_E181_PLAN_ONLY") == "1":   # E181 (default off): no v40 first; the via-free plan route gets the whole budget_s
        return _e161_plan(inp, out, budget_s, seed)
    plan_info = None
    e155 = os.environ.get("PCB_E155")''',1)
open(p,'w').write(s)
p='router/e143_launch.py'; s=open(p).read()
s=s.replace('''        "e180m30"''','''        "e181p": {"PCB_E181_PLAN_ONLY": "1", "PCB_WITH_RULES": "1"},
        "e180m30"''',1)
s=s.replace('"e180p", "e180m30", "e180off")','"e180p", "e180m30", "e180off", "e181p")',1)
open(p,'w').write(s)
