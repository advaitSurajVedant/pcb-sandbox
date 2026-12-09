import json, glob
root = "/home/advait/pcb-sandbox/runs/eval/"
for f in sorted(glob.glob(root + "fr-keepout@v74-e14-*/*/pcbench__karabas*/s*/cpu.json")):
    c = json.load(open(f))["cmd"]; print(f.split("eval/")[1][:70], c[10], c[13])
