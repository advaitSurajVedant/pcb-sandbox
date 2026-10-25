import subprocess, sys, json
R = "runs/builder/e077/e096run/"
for b in ["kitspace_120-channel-test-board", "bobc_matrix_clock"]:
    for a in (0, 3):
        d = R + b + "/arm%d/" % a
        o = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", d + "out.kicad_pcb", "--input", d + "input.kicad_pcb"],
                           capture_output=True, text=True)
        open("runs/builder/e097/aut_%s_%d.json" % (b, a), "w").write(o.stdout)
        print(b, a, len(o.stdout), o.stderr[-150:])
d = json.load(open("runs/builder/e097/aut_kitspace_120-channel-test-board_3.json"))
print(list(d))
for k, v in d.items():
    print(k, str(v)[:400])
