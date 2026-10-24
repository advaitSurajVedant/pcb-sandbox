import sys, numpy as np
sys.path.insert(0,'.')
from router.learn.difficulty.stats import load, opens_of, split_of
from router.learn.difficulty.train import xy, auc
ts=load(); sp=split_of([t["board"] for t in ts], opens_of(ts))
for part in ("train","held_out"):
    X,y,yc,b=xy(ts,set(sp[part]))
    print(part,len(X),"champ_open",yc.sum(),"ver mean",round(float(y.mean()),3),"corr(y,yc)",round(float(np.corrcoef(y,yc)[0,1]),2))
    print(" ".join(f"{n}:{auc(X[:,i],yc):.2f}" for i,n in enumerate(ts[0]["features"])))
