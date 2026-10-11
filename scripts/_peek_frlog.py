import re,glob,collections
c=collections.Counter(); ex={}
for p in glob.glob("/home/advait/pcb-sandbox/runs/builder/pool-v2-route*/*/wd/fr-work/freerouting.log")+glob.glob("/home/advait/pcb-sandbox/runs/builder/pool-v2-b6/v4*/*/wd/fr-work/freerouting.log"):
    for l in open(p,errors="replace"):
        m=re.sub(r"^\S+ \S+ \w+\s+(\[[^\]]*\] )?","",l.strip())
        k=re.sub(r"[-\d.]+","#",m)[:70]
        if re.search(r"improv|since pass|time limit|timeout|timed out|Stopping|interrupt|cancel",l,re.I):
            c[k]+=1; ex.setdefault(k,m[:200])
for k,n in c.most_common(15): print(n,ex[k])
