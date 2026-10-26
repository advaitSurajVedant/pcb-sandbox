import importlib.util, json, sys, math
sys.path.insert(0, "/home/advait/pcb-sandbox")
spec = importlib.util.spec_from_file_location("autopsy", "/home/advait/pcb-sandbox/tools/autopsy.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
B = "/home/advait/pcb-sandbox/runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2/pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield/s0/"
inp = B + "input.kicad_pcb"
R = "/home/advait/pcb-sandbox/runs/builder/e146/"
after = m.autopsy(R + "afterfr.kicad_pcb", inp)
final = json.load(open("/home/advait/pcb-sandbox/runs/autopsy/fr-keepout@v40-e13-c1/dev-v2-rs2/pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield.json"))
print("afterfr opens", after["opens"], after["classes"])
print("final opens", final["opens"], final["classes"])
fo = [x for x in final["list"] if x["class"] == "free"]
ao = after["list"]
def near(p, q): return math.dist(p, q) < 0.5
out = []
for x in fo:
    hit = [y for y in ao if y["net"] == x["net"] and ((near(y["a"], x["a"]) and near(y["b"], x["b"])) or (near(y["a"], x["b"]) and near(y["b"], x["a"])))]
    out.append({"net": x["net"], "len": x["length"], "open_after_first_fr": bool(hit)})
    print(out[-1])
json.dump({"afterfr": after["opens"], "final": final["opens"], "free": out}, open(R + "classify.json", "w"))
