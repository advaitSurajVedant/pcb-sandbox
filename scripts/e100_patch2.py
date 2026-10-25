"""One-off: add arm 5 (= 3O, E100) to router/e077_ceiling.py."""
p = '/home/advait/pcb-sandbox/router/e077_ceiling.py'
t = open(p).read()
new = '''    if 5 in ARMS:  # E100 arm 3O = arm 3 with each bus forced onto the designer's layer (PCB_E100_ORACLE_LAYER=1)
        subprocess.run(["/usr/bin/python3", __file__, "--prep3", row["fixture"], str(ROOT / row["input"]), str(wd),
                        "600", "arm3O"], capture_output=True, text=True, cwd=ROOT,
                       env=dict(os.environ, PCB_E100_ORACLE_LAYER="1"))
        i3 = json.loads((wd / "arm3O" / "info.json").read_text())
        if skip_route:
            rows.append(dict(board=row["board"], arm="3O", dry=True, **i3))
            return rows
        d3 = wd / "arm3O"
        secs, rc = route(d3, budget)
        rows.append(measure(row, "3O", d3, secs, rc, dict(base, **i3)))
    if skip_route:
        info2 = prep_sub'''
t = t.replace('''    if skip_route:
        info2 = prep_sub''', new, 1)
t = t.replace('for k in (0, 1, 2, 3, "3L"):', 'for k in (0, 1, 2, 3, "3L", "3O"):', 1)
open(p, 'w').write(t)
s = open('/home/advait/pcb-sandbox/router/e098_launch.py').read()
s = s.replace("E098: arm 0 (v40 alone, rerun), arm 3 (bus core PCB_E091=1 PCB_E096=1, then v40, as E096) and arm 3L (the same core\nsteered by the corridor network, w = PCB_E098_W default 3, then v40)",
              "E100: arm 0 (v40 alone, rerun), arm 3 (bus core PCB_E091=1 PCB_E096=1, then v40, as E096) and arm 3O (the same core\nwith each bus forced onto the designer's layer, PCB_E100_ORACLE_LAYER=1 set for that arm only, then v40)")
s = s.replace("arm 3L only", "arm 3O only")
s = s.replace(', PCB_E098_W=os.environ.get("PCB_E098_W", "3")', '')
s = s.replace('"4" if mode == "dry" else "0,3,4"', '"5" if mode == "dry" else "0,3,5"').replace('"e098"', '"e100"')
open('/home/advait/pcb-sandbox/router/e100_launch.py', 'w').write(s)
