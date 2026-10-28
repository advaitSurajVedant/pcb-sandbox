import glob, os
R = "runs/wt/e14-v54-r1/runs/eval/fr-keepout@v54-e14-c1/dev-v2-rs2"
for k in ["flypi", "Horticulture", "PSLab", "120-channel", "ExG", "P8000", "Aleste"]:
    for d in glob.glob(R + "/*" + k + "*/s0"):
        print(d.split("/")[-2])
        print(sorted(os.listdir(d)))
        for a in glob.glob(d + "/e182_arms/*"):
            print(" ", a.split("/")[-1], sorted(os.listdir(a)))
        j = d + "/e182.json"
        if os.path.exists(j):
            print(open(j).read()[:900])
        break
