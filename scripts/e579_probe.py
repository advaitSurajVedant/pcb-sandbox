import json, glob, os
root = "/home/advait/pcb-sandbox/"
base = root + "runs/wt/e14-v74/runs/eval/fr-keepout@v74-e14-q1/dev-v2-rs2"
if not os.path.isdir(base):
    base = root + "runs/eval/fr-keepout@v74-e14-q1/dev-v2-rs2"
print(base, os.path.isdir(base))
for b in ("kitspace_PSLab", "kitspace_120-channel-test-board", "karabas-nano_karabas-nano-revB", "P8000_WDC"):
    for f in sorted(glob.glob(f"{base}/pcbench__{b}*/s*/cpu.json")):
        c = json.load(open(f))["cmd"]
        print(f.split("dev-v2-rs2/")[1][:60], c[1:6], c[10], c[13])
for f in glob.glob(root + "runs/e581/out/r1/bobc_matrix_clock/router.log")[:1]:
    print(open(f).read()[:400])
