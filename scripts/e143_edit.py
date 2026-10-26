import json, os, sys
sys.path.insert(0, ".")
from eval import budget
p = "router/e143_launch.py"
s = open(p).read()
s = s.replace('''"combo": {"PCB_E143_PLANES": "1", "PCB_E143_VIA": "300", "PCB_E143_DIR": "10"}}''', '''"via120": {"PCB_E143_VIA": "120"},
        "combo": {"PCB_E143_PLANES": "1", "PCB_E143_VIA": "120"}}''')
s = s.replace('''if __name__ == "__main__":
    arms''', '''if __name__ == "__main__" and sys.argv[1] == "--jobs":
    # --jobs <file.json> <parallel> [budget override]: list of [arm, board]; one pool, longest budget first
    pairs = json.load(open(sys.argv[2]))
    par = int(sys.argv[3])
    ov = float(sys.argv[4]) if len(sys.argv) > 4 else 0
    jobs = [(a, n, ov) for a, n in pairs]
    jobs.sort(key=lambda j: -(j[2] or budget.for_board("dev-v2-rs2", "pcbench__" + j[1])["route_s"]))
    with ThreadPoolExecutor(par) as ex:
        print(json.dumps(list(ex.map(run, jobs))))
elif __name__ == "__main__":
    arms''')
s = s.replace("combo (planes + via300 + dir10)", "via120, combo (planes + via120)")
open(p, "w").write(s)
bs4 = ["OpenHardwareExG_Shield_OpenHardwareExG_Shield", "kitspace_BalthazarKeyboard3-keycaps", "kitspace_PSLab",
       "karabas-nano_karabas-nano-revB", "kitspace_120-channel-test-board"]
j = [[a, b] for a in ["off", "planes", "via120", "combo"] for b in bs4]
j += [[a, b] for a in ["k25", "k15"] for b in bs4[2:]]
j += [["e145", b] for b in (bs4[0], bs4[3])]
os.makedirs("runs/builder/e143", exist_ok=True)
json.dump(j, open("runs/builder/e143/dsza_jobs.json", "w"))
bs = [budget.for_board("dev-v2-rs2", "pcbench__" + x)["route_s"] for a, x in j]
print(len(j), sum(bs), max(bs), (sum(bs) / 8 + max(bs)) / 60 + 15)
