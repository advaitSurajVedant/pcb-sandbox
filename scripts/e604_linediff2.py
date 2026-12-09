import json
c = json.load(open("runs/eval/fr-keepout@v74-e14-t1/dev-v2-rs2/pcbench__srambo_1_srambo_1/s0/cpu.json"))["cmd"]
i = c.index("-m")
tail = c[i+1:]
mine = "router.fr_keepout.v71 1878.0 0 --grid-net-width --reroute-net-width --mask-clearance --grid-rules --fr-ripup --grid-legal --dangling-clean --power-pour-after --retry-left".split()
flags = [a for a in tail if a.startswith("--")]
print("srambo env", [a for a in c if "=" in a and not a.startswith("/")])
print("srambo flags", flags)
print("flags equal row tail:", flags == [a for a in mine if a.startswith("--")])
