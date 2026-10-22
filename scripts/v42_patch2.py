p='router/fr_keepout/__main__.py'; s=open(p).read()
s=s.replace('DANGLING_CLEAN = False  #','DANGLING_KEEP = False  # pcb-7ji9 (v42): `--dangling-keep-connected` undoes a stub-deletion round that raises the open count\nDANGLING_CLEAN = False  #',1)
s=s.replace('dangling.clean(out, rules if rules.exists() else inp, inp, t0 + budget_s - 3.0)','dangling.clean(out, rules if rules.exists() else inp, inp, t0 + budget_s - 3.0,\n                                             keep_connected=DANGLING_KEEP)')
s=s.replace('''            print("dangling-clean: rounds=%d deleted=%d left=%s" % (d["rounds"], d["deleted"], d["left"]),
                  file=sys.stderr, flush=True)''','''            print("dangling-clean: rounds=%d deleted=%d left=%s" % (d["rounds"], d["deleted"], d["left"]),
                  file=sys.stderr, flush=True)
            if d.get("guard"):
                g = d["guard"]
                print("dangling-guard: rounds=%d deleted=%d undone=%d opens before/after=%s/%s" % (
                    g["rounds"], d["deleted"], g["undone"], g["opens_before"], g["opens_after"]),
                    file=sys.stderr, flush=True)''')
s=s.replace('''    if "--retry-left" in a:  # pcb-n5fn (v40)''','''    if "--dangling-keep-connected" in a:  # pcb-7ji9 (v42)
        a.remove("--dangling-keep-connected")
        globals()["DANGLING_KEEP"] = True
    if "--retry-left" in a:  # pcb-n5fn (v40)''')
open(p,'w').write(s)
