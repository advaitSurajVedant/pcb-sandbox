import sys, glob, json
sys.path.insert(0, "/home/advait/pcb-sandbox")
import pcbnew
from router.bundle_finish.exact import Field
a = json.load(open(glob.glob('runs/autopsy/fr-keepout@v40-e11-r2/dev-v2-rs2/pcbench__*PSLab*.json')[0]))
b = pcbnew.LoadBoard(a["routed"])
fl = Field(b, (140, 80, 170, 100), 0.025)
inv = {v: k for k, v in fl.ids.items()}
x, y = 155.125, 90.65
i, j = fl.ix(x, y)
print("me", fl.ids.get("/MCLR"), [(l, inv.get(int(fl.lab[l, i, j]))) for l in range(3)])
s = fl.free("/MCLR")
print(s[:, i, j])
for dx in (-2, -1, 0, 1, 2):
    print([inv.get(int(fl.lab[1, i + dx, j + dy])) for dy in range(-6, 7, 2)])
print(fl.plc[:, i, j], fl.clr)
