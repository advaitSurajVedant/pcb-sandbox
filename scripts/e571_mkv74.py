import json, subprocess
R = "/home/advait/pcb-sandbox/"
s = open(R + "router/fr_keepout/v73.py").read()
s = s.replace("fr-keepout-v73 entry point (E565)", "fr-keepout-v74 entry point (E571: v73 + PCB_E571_HOLE_CLR=1 for both arms; the own finisher keeps each drilled hole's clearance)\nv73 text follows. (E565)", 1)
s = s.replace("    procs = {}\n", "    procs = {}\n    hole_clr = {}\n", 1)
s = s.replace('        env = dict(os.environ)\n', '        env = dict(os.environ)\n        env["PCB_E571_HOLE_CLR"] = "1"\n        hole_clr[arm] = int(env["PCB_E571_HOLE_CLR"])\n', 1)
s = s.replace('"rc": procs["A"][0].returncode}', '"rc": procs["A"][0].returncode, "e571_hole_clr": hole_clr["A"]}', 1)
s = s.replace('"rc": procs["B"][0].returncode}', '"rc": procs["B"][0].returncode, "e571_hole_clr": hole_clr["B"]}', 1)
s = s.replace("[v73]", "[v74]").replace('prefix="v73_"', 'prefix="v74_"')
open(R + "router/fr_keepout/v74.py", "w").write(s)
out = subprocess.run(["python3", R + "tools/lab.py", "version", "stages", "fr-keepout-v73"], capture_output=True, text=True, cwd=R).stdout
open(R + "runs/builder/e571/stages.json", "w").write(out)
d = json.loads(out)
print([(x["id"], x.get("params")) for x in d])
