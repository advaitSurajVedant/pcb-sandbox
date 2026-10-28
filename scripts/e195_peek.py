import glob,os
R="runs/wt/e14-v54-r1/runs/eval/fr-keepout@v54-e14-c1/dev-v2-rs2"
d=glob.glob(R+"/*flypi/s0")[0]
for a in ("v40","plan"):
    s=d+"/e182_arms/"+a+"/score"
    print(a,os.path.isdir(s),os.listdir(s) if os.path.isdir(s) else open(s).read()[:300])
print(open(d+"/e182_arms/v40/log.json").read()[:500])
