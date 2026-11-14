import re,glob,sys
for t in (1,2):
    D=f"runs/eval/fr-keepout@v70-e14-t{t}/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/fr-work/"
    for f in sorted(glob.glob(D+"freerouting*.log")):
        L=open(f,errors="replace").read().splitlines()
        print("==",t,f.split('/')[-1],len(L))
        pat=re.compile(r"(pass|unrouted|incomplete|completed|finished)",re.I)
        hits=[l for l in L if pat.search(l)]
        print(len(hits))
        for l in hits[:3]+hits[-3:]: print(l[:200])
