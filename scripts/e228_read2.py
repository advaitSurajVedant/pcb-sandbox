import subprocess, re, collections, json
R="runs/builder/e204"
for b in ["kitspace_PSLab","kitspace_120-channel-test-board"]:
    for a in ["model","random","oracle"]:
        d=f"{R}/e228use/{b}-model" if a=="model" else f"{R}/{b}-{a}"
        p=subprocess.run(["uv","run","python","tools/autopsy.py","board",d+"/routed.kicad_pcb","--input",d+"/input.kicad_pcb"],capture_output=True,text=True)
        c=collections.Counter(l.split()[0] for l in p.stdout.splitlines() if re.match(r"^\s+(free|via|wires|walled)\s",l))
        hd=[l for l in p.stdout.splitlines() if re.search(r"open|via|DRC|short",l,re.I) and not re.match(r"^\s+(free|via|wires|walled)\s",l)][:3]
        try: dr=json.load(open(d+"/drc.json")); dr=str(dr)[:150]
        except Exception as e: dr=str(e)
        print(b[9:],a,dict(c),hd,dr)
