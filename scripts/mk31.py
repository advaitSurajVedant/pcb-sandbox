s=open('scripts/fastloop_fr.py').read()
s=s.replace('''minus = None
if args and args[0] == "--minus":
    args.pop(0)
    minus = args.pop(0)''','''minus = []
while args and args[0] == "--minus":
    args.pop(0)
    minus.append(args.pop(0))''')
s=s.replace('argv = [x for x in argv if x != minus]','argv = [x for x in argv if x not in minus]')
s=s.replace('fr-keepout-v29/fixed','fr-keepout-v31/fixed')
s=s.replace('"minus": minus,','"minus": minus, "argv": argv[5:],')
s=s.replace('    txt = (p.stdout or "") + (p.stderr or "")\n','    txt = (p.stdout or "") + (p.stderr or "")\n    row["mask_floor_seen"] = "mask_clearance_floor_mm" in txt\n')
open('scripts/fastloop_fr31.py','w').write(s)
